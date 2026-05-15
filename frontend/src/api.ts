export type TicketStatus = "OPEN" | "IN_PROGRESS" | "IN_REVIEW" | "CLOSED";
export type TicketPriority = "LOW" | "MEDIUM" | "HIGH" | "URGENT";

export type AuthUser = {
  id: number;
  email: string;
  full_name: string;
  avatar_url: string | null;
};

export type User = AuthUser & {
  created_at: string | null;
  updated_at: string | null;
};

export type Ticket = {
  id: number;
  title: string;
  description: string;
  author_id: number;
  assignee_id: number | null;
  status: TicketStatus;
  priority: TicketPriority;
  created_at: string;
  updated_at: string | null;
};

export type Comment = {
  id: number;
  ticket_id: number;
  author_id: number;
  body: string;
  created_at: string;
};

export type Attachment = {
  id: number;
  ticket_id: number;
  uploaded_by_id: number;
  filename: string;
  content_type: string;
  size_bytes: number;
  created_at: string;
};

export type AssistantResponse = {
  answer: string;
  operations: Array<{
    operation: string;
    status: string;
    details: Record<string, unknown> | null;
  }>;
};

export type Filters = {
  search?: string;
  status?: TicketStatus | "";
  priority?: TicketPriority | "";
  assignee_id?: string;
  author_id?: string;
};

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

let authToken = localStorage.getItem("ordibi_access_token") ?? "";

export function setAuthToken(token: string) {
  authToken = token;
  if (token) {
    localStorage.setItem("ordibi_access_token", token);
  } else {
    localStorage.removeItem("ordibi_access_token");
  }
}

export function getAuthToken() {
  return authToken;
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);

  if (!(init.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  if (authToken) {
    headers.set("Authorization", `Bearer ${authToken}`);
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers,
  });

  if (response.status === 204) {
    return undefined as T;
  }

  const text = await response.text();
  const data = text ? JSON.parse(text) : null;

  if (!response.ok) {
    const detail = data?.detail ?? data?.message ?? "La API no pudo completar la solicitud.";
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
  }

  return data as T;
}

async function firstSuccessful<T>(paths: string[], init: RequestInit = {}) {
  let lastError: unknown;

  for (const path of paths) {
    try {
      return await request<T>(path, init);
    } catch (error) {
      lastError = error;
    }
  }

  throw lastError;
}

export const api = {
  health: () => request<{ status: string }>("/health"),
  loginWithGoogle: (idToken: string) =>
    request<{ access_token: string; token_type: string; user: AuthUser }>("/auth/google", {
      method: "POST",
      body: JSON.stringify({ id_token: idToken }),
    }),
  me: () => request<User>("/users/me"),
  users: () => request<User[]>("/users"),
  tickets: (filters: Filters) => {
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (value) params.set(key, value);
    });
    const query = params.toString();
    return request<Ticket[]>(`/tickets${query ? `?${query}` : ""}`);
  },
  createTicket: (payload: {
    title: string;
    description: string;
    priority: TicketPriority;
    assignee_id: number | null;
  }) =>
    request<Ticket>("/tickets", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  updateTicketStatus: (ticketId: number, status: TicketStatus) =>
    request<void>(`/tickets/${ticketId}/status`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    }),
  comments: (ticketId: number) => firstSuccessful<Comment[]>([`/tickets/${ticketId}/comments`, `/${ticketId}/comments`]),
  addComment: (ticketId: number, body: string) =>
    firstSuccessful<Comment>([`/tickets/${ticketId}/comments`, `/${ticketId}/comments`], {
      method: "POST",
      body: JSON.stringify({ body }),
    }),
  attachments: (ticketId: number) =>
    firstSuccessful<Attachment[]>([`/tickets/${ticketId}/attachments`, `/notifications/tickets/${ticketId}/attachments`]),
  uploadAttachment: (ticketId: number, file: File) => {
    const form = new FormData();
    form.append("file", file);
    return firstSuccessful<Attachment>([`/tickets/${ticketId}/attachments`, `/notifications/tickets/${ticketId}/attachments`], {
      method: "POST",
      body: form,
    });
  },
  downloadAttachment: (attachmentId: number) =>
    firstSuccessful<{ download_url: string }>([
      `/attachments/${attachmentId}/download`,
      `/notifications/attachments/${attachmentId}/download`,
    ]),
  deleteAttachment: (attachmentId: number) =>
    firstSuccessful<void>([`/attachments/${attachmentId}`, `/notifications/attachments/${attachmentId}`], { method: "DELETE" }),
  askAssistant: async (message: string) => {
    const response = await request<unknown>("/assistant/chat", {
      method: "POST",
      body: JSON.stringify({ message }),
    });

    return normalizeAssistantResponse(response);
  },
};

function normalizeAssistantResponse(response: unknown): AssistantResponse {
  if (!response || typeof response !== "object") {
    return { answer: "", operations: [] };
  }

  const data = response as Record<string, unknown>;
  const answer = [data.answer, data.response, data.message, data.content].find((value): value is string => typeof value === "string") ?? "";

  return {
    answer,
    operations: Array.isArray(data.operations) ? data.operations.map(normalizeAssistantOperation) : [],
  };
}

function normalizeAssistantOperation(operation: unknown) {
  if (!operation || typeof operation !== "object") {
    return {
      operation: "operation",
      status: "unknown",
      details: null,
    };
  }

  const data = operation as Record<string, unknown>;

  return {
    operation: typeof data.operation === "string" ? data.operation : "operation",
    status: typeof data.status === "string" ? data.status : "unknown",
    details: data.details && typeof data.details === "object" ? (data.details as Record<string, unknown>) : null,
  };
}
