import { getAuthToken } from "./api";

export type NotificationEvent = {
  id: string;
  type: string;
  title: string;
  message: string;
  ticket_id: number | null;
  created_at: string;
  read_at?: string | null;
  metadata?: Record<string, unknown> | null;
};

export type AppSyncConnectionStatus = "disabled" | "connecting" | "connected" | "reconnecting" | "error";

type SubscribeOptions = {
  onNotification: (notification: NotificationEvent) => void;
  onStatusChange: (status: AppSyncConnectionStatus) => void;
  onError?: (message: string) => void;
};

type GraphQlRealtimeMessage = {
  id?: string;
  type: string;
  payload?: {
    data?: Record<string, unknown>;
    errors?: Array<{ message?: string }>;
    error?: string;
  };
};

const DEFAULT_SUBSCRIPTION = `
  subscription OnNotification {
    onNotification {
      id
      type
      title
      message
      ticket_id
      created_at
      read_at
      metadata
    }
  }
`;

const GRAPHQL_WS_PROTOCOL = "graphql-ws";

export function subscribeToNotifications({ onNotification, onStatusChange, onError }: SubscribeOptions) {
  const config = getAppSyncConfig();
  if (!config) {
    onStatusChange("disabled");
    return () => undefined;
  }

  let socket: WebSocket | null = null;
  let disposed = false;
  let reconnectTimer: number | null = null;
  let keepAliveTimer: number | null = null;
  let retryAttempt = 0;

  const close = () => {
    disposed = true;
    clearReconnectTimer();
    clearKeepAliveTimer();
    socket?.close();
  };

  const connect = () => {
    if (disposed) return;
    onStatusChange(retryAttempt > 0 ? "reconnecting" : "connecting");

    try {
      socket = new WebSocket(buildRealtimeUrl(config), GRAPHQL_WS_PROTOCOL);
    } catch (error) {
      scheduleReconnect(getErrorMessage(error));
      return;
    }

    socket.onopen = () => {
      socket?.send(JSON.stringify({ type: "connection_init" }));
      resetKeepAliveTimer();
    };

    socket.onmessage = (event) => {
      const message = parseMessage(event.data);
      if (!message) return;

      if (message.type === "connection_ack") {
        retryAttempt = 0;
        onStatusChange("connected");
        socket?.send(
          JSON.stringify({
            id: "notifications",
            type: "start",
            payload: {
              data: JSON.stringify({
                query: config.subscription,
                variables: config.variables,
              }),
              extensions: {
                authorization: config.authorization,
              },
            },
          }),
        );
        return;
      }

      if (message.type === "ka") {
        resetKeepAliveTimer();
        return;
      }

      if (message.type === "data") {
        const notification = extractNotification(message.payload?.data);
        if (notification) onNotification(notification);
        return;
      }

      if (message.type === "error" || message.type === "connection_error") {
        const messageText = getPayloadError(message);
        onError?.(messageText);
        onStatusChange("error");
      }
    };

    socket.onerror = () => {
      onError?.("No se pudo abrir la conexión realtime de notificaciones.");
    };

    socket.onclose = () => {
      if (!disposed) scheduleReconnect("La conexión realtime de notificaciones se cerró.");
    };
  };

  const scheduleReconnect = (message: string) => {
    if (disposed) return;
    onError?.(message);
    onStatusChange("reconnecting");
    clearReconnectTimer();
    clearKeepAliveTimer();
    const delay = Math.min(30_000, 1_000 * 2 ** retryAttempt);
    retryAttempt += 1;
    reconnectTimer = window.setTimeout(connect, delay);
  };

  const resetKeepAliveTimer = () => {
    clearKeepAliveTimer();
    keepAliveTimer = window.setTimeout(() => {
      socket?.close();
    }, 5 * 60_000);
  };

  const clearReconnectTimer = () => {
    if (reconnectTimer) {
      window.clearTimeout(reconnectTimer);
      reconnectTimer = null;
    }
  };

  const clearKeepAliveTimer = () => {
    if (keepAliveTimer) {
      window.clearTimeout(keepAliveTimer);
      keepAliveTimer = null;
    }
  };

  connect();

  return close;
}

function getAppSyncConfig() {
  const graphqlUrl = import.meta.env.VITE_APPSYNC_GRAPHQL_URL;
  if (!graphqlUrl) return null;

  const authorization = buildAuthorization(graphqlUrl);

  return {
    graphqlUrl,
    authorization,
    subscription: import.meta.env.VITE_APPSYNC_NOTIFICATIONS_SUBSCRIPTION?.trim() || DEFAULT_SUBSCRIPTION,
    variables: parseVariables(import.meta.env.VITE_APPSYNC_NOTIFICATIONS_VARIABLES),
  };
}

function buildAuthorization(graphqlUrl: string): Record<string, string> {
  const host = new URL(graphqlUrl).host;
  const apiKey = import.meta.env.VITE_APPSYNC_API_KEY;
  const authMode = import.meta.env.VITE_APPSYNC_AUTH_MODE ?? (apiKey ? "api_key" : "bearer");
  const token = getAuthToken();

  if (authMode === "api_key") {
    return { host, "x-api-key": apiKey ?? "" };
  }

  if (authMode === "jwt") {
    return { host, Authorization: token };
  }

  return { host, Authorization: token ? `Bearer ${token}` : "" };
}

function buildRealtimeUrl({
  graphqlUrl,
  authorization,
}: {
  graphqlUrl: string;
  authorization: Record<string, string>;
}) {
  const url = new URL(graphqlUrl);
  url.protocol = "wss:";
  url.hostname = url.hostname.replace("appsync-api", "appsync-realtime-api");
  url.searchParams.set("header", base64UrlEncode(JSON.stringify(authorization)));
  url.searchParams.set("payload", base64UrlEncode(JSON.stringify({})));
  return url.toString();
}

function extractNotification(data: Record<string, unknown> | undefined): NotificationEvent | null {
  if (!data) return null;

  const candidate = Object.values(data).find((value) => value && typeof value === "object") as Record<string, unknown> | undefined;
  if (!candidate) return null;

  const id = valueToString(candidate.id) || crypto.randomUUID();
  const createdAt = valueToString(candidate.created_at) || valueToString(candidate.createdAt) || new Date().toISOString();

  return {
    id,
    type: valueToString(candidate.type) || "NOTIFICATION",
    title: valueToString(candidate.title) || "Nueva notificación",
    message: valueToString(candidate.message) || valueToString(candidate.body) || "",
    ticket_id: valueToNumber(candidate.ticket_id ?? candidate.ticketId),
    created_at: createdAt,
    read_at: valueToString(candidate.read_at ?? candidate.readAt) || null,
    metadata: typeof candidate.metadata === "object" && candidate.metadata !== null ? (candidate.metadata as Record<string, unknown>) : null,
  };
}

function parseMessage(data: unknown): GraphQlRealtimeMessage | null {
  if (typeof data !== "string") return null;

  try {
    return JSON.parse(data) as GraphQlRealtimeMessage;
  } catch {
    return null;
  }
}

function parseVariables(value: string | undefined) {
  if (!value) return {};

  try {
    return JSON.parse(value) as Record<string, unknown>;
  } catch {
    return {};
  }
}

function valueToString(value: unknown) {
  return typeof value === "string" ? value : "";
}

function valueToNumber(value: unknown) {
  if (typeof value === "number") return value;
  if (typeof value === "string" && value.trim()) return Number(value);
  return null;
}

function getPayloadError(message: GraphQlRealtimeMessage) {
  return (
    message.payload?.errors?.find((error) => error.message)?.message ??
    message.payload?.error ??
    "AppSync rechazó la suscripción de notificaciones."
  );
}

function getErrorMessage(error: unknown) {
  return error instanceof Error ? error.message : "No se pudo conectar con AppSync.";
}

function base64UrlEncode(value: string) {
  const base64 = btoa(unescape(encodeURIComponent(value)));
  return base64.replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/g, "");
}
