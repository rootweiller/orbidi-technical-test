import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  Bell,
  Bot,
  CheckCheck,
  ChevronRight,
  Circle,
  Download,
  FileUp,
  Filter,
  LogOut,
  MessageSquare,
  Plus,
  RefreshCw,
  Search,
  Send,
  TicketIcon,
  Trash2,
  UserRound,
} from "lucide-react";
import {
  api,
  type AssistantResponse,
  type Attachment,
  type AuthUser,
  type Comment,
  type Filters,
  setAuthToken,
  type Ticket,
  type TicketPriority,
  type TicketStatus,
  type User,
} from "./api";
import {
  subscribeToNotifications,
  type AppSyncConnectionStatus,
  type NotificationEvent,
} from "./appsync";

const statuses: TicketStatus[] = ["OPEN", "IN_PROGRESS", "IN_REVIEW", "CLOSED"];
const priorities: TicketPriority[] = ["LOW", "MEDIUM", "HIGH", "URGENT"];

const statusLabels: Record<TicketStatus, string> = {
  OPEN: "Abierto",
  IN_PROGRESS: "En progreso",
  IN_REVIEW: "En revisión",
  CLOSED: "Cerrado",
};

const priorityLabels: Record<TicketPriority, string> = {
  LOW: "Baja",
  MEDIUM: "Media",
  HIGH: "Alta",
  URGENT: "Urgente",
};

const initialFilters: Filters = {
  search: "",
  status: "",
  priority: "",
  assignee_id: "",
  author_id: "",
};

type TicketDraft = {
  title: string;
  description: string;
  priority: TicketPriority;
  assignee_id: string;
};

const initialDraft: TicketDraft = {
  title: "",
  description: "",
  priority: "MEDIUM",
  assignee_id: "",
};

type GoogleCredentialResponse = {
  credential?: string;
};

declare global {
  interface Window {
    google?: {
      accounts: {
        id: {
          initialize: (config: { client_id: string; callback: (response: GoogleCredentialResponse) => void }) => void;
          renderButton: (element: HTMLElement, options: Record<string, unknown>) => void;
          disableAutoSelect: () => void;
        };
      };
    };
  }
}

export function App() {
  const [user, setUser] = useState<AuthUser | null>(() => {
    const stored = localStorage.getItem("ordibi_user");
    return stored ? (JSON.parse(stored) as AuthUser) : null;
  });
  const [users, setUsers] = useState<User[]>([]);
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [filters, setFilters] = useState<Filters>(initialFilters);
  const [draft, setDraft] = useState<TicketDraft>(initialDraft);
  const [comments, setComments] = useState<Comment[]>([]);
  const [attachments, setAttachments] = useState<Attachment[]>([]);
  const [commentDraft, setCommentDraft] = useState("");
  const [assistantDraft, setAssistantDraft] = useState("");
  const [assistantHistory, setAssistantHistory] = useState<Array<{ prompt: string; response: AssistantResponse }>>([]);
  const [notifications, setNotifications] = useState<NotificationEvent[]>([]);
  const [notificationsStatus, setNotificationsStatus] = useState<AppSyncConnectionStatus>("disabled");
  const [notificationsNotice, setNotificationsNotice] = useState("");
  const [isNotificationsOpen, setIsNotificationsOpen] = useState(false);
  const [isAssistantLoading, setIsAssistantLoading] = useState(false);
  const [apiStatus, setApiStatus] = useState<"checking" | "online" | "offline">("checking");
  const [googleStatus, setGoogleStatus] = useState<"idle" | "loading" | "ready" | "missing-client" | "failed">("idle");
  const [isAuthenticating, setIsAuthenticating] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [isCreating, setIsCreating] = useState(false);
  const [error, setError] = useState("");

  const selectedTicket = tickets.find((ticket) => ticket.id === selectedId) ?? tickets[0] ?? null;
  const unreadNotifications = notifications.filter((notification) => !notification.read_at).length;
  const selectedTicketIdRef = useRef<number | null>(null);
  const loadTicketsRef = useRef<() => void>(() => undefined);
  const loadTicketActivityRef = useRef<(ticketId: number) => void>(() => undefined);

  const userById = useMemo(() => new Map(users.map((member) => [member.id, member])), [users]);

  const stats = useMemo(
    () =>
      statuses.map((status) => ({
        status,
        count: tickets.filter((ticket) => ticket.status === status).length,
      })),
    [tickets],
  );

  const loadTickets = useCallback(async () => {
    setIsLoading(true);
    setError("");
    try {
      const items = await api.tickets(filters);
      setTickets(items);
      setSelectedId((current) => (current && items.some((ticket) => ticket.id === current) ? current : items[0]?.id ?? null));
    } catch (caught) {
      setError(getErrorMessage(caught));
    } finally {
      setIsLoading(false);
    }
  }, [filters]);

  const loadWorkspace = useCallback(async () => {
    setIsLoading(true);
    setError("");
    try {
      const [members, items] = await Promise.all([api.users(), api.tickets(filters)]);
      setUsers(members);
      setTickets(items);
      setSelectedId((current) => current ?? items[0]?.id ?? null);
    } catch (caught) {
      setError(getErrorMessage(caught));
    } finally {
      setIsLoading(false);
    }
  }, [filters]);

  const loadTicketActivity = useCallback(async (ticketId: number) => {
    try {
      const [nextComments, nextAttachments] = await Promise.all([api.comments(ticketId), api.attachments(ticketId)]);
      setComments(nextComments);
      setAttachments(nextAttachments);
    } catch (caught) {
      setError(getErrorMessage(caught));
    }
  }, []);

  const handleGoogleCredential = useCallback(async (idToken: string) => {
    setIsAuthenticating(true);
    setError("");
    try {
      const session = await api.loginWithGoogle(idToken);
      setAuthToken(session.access_token);
      setUser(session.user);
      localStorage.setItem("ordibi_user", JSON.stringify(session.user));
    } catch (caught) {
      setError(getErrorMessage(caught));
    } finally {
      setIsAuthenticating(false);
    }
  }, []);

  useEffect(() => {
    api
      .health()
      .then(() => setApiStatus("online"))
      .catch(() => setApiStatus("offline"));
  }, []);

  useEffect(() => {
    if (!user) return;
    void loadWorkspace();
  }, [loadWorkspace, user]);

  useEffect(() => {
    if (!user) return;
    void loadTickets();
  }, [loadTickets, user]);

  useEffect(() => {
    if (!selectedTicket) return;
    void loadTicketActivity(selectedTicket.id);
  }, [loadTicketActivity, selectedTicket]);

  useEffect(() => {
    selectedTicketIdRef.current = selectedTicket?.id ?? null;
  }, [selectedTicket?.id]);

  useEffect(() => {
    loadTicketsRef.current = () => {
      void loadTickets();
    };
  }, [loadTickets]);

  useEffect(() => {
    loadTicketActivityRef.current = (ticketId: number) => {
      void loadTicketActivity(ticketId);
    };
  }, [loadTicketActivity]);

  useEffect(() => {
    if (!user) return;

    return subscribeToNotifications({
      onStatusChange: setNotificationsStatus,
      onError: setNotificationsNotice,
      onNotification: (notification) => {
        setNotifications((current) => {
          const existingIndex = current.findIndex((item) => item.id === notification.id);
          if (existingIndex >= 0) {
            const next = [...current];
            next[existingIndex] = notification;
            return next;
          }

          return [notification, ...current].slice(0, 30);
        });

        if (notification.ticket_id) {
          loadTicketsRef.current();
        }

        if (notification.ticket_id && notification.ticket_id === selectedTicketIdRef.current) {
          loadTicketActivityRef.current(notification.ticket_id);
        }
      },
    });
  }, [user]);

  useEffect(() => {
    const clientId = import.meta.env.VITE_GOOGLE_CLIENT_ID;
    const container = document.getElementById("google-signin");
    if (user) return;
    if (!clientId) {
      setGoogleStatus("missing-client");
      return;
    }
    if (!container) return;

    const loadGoogle = () => {
      if (!window.google) {
        setGoogleStatus("failed");
        return;
      }

      container.innerHTML = "";
      window.google.accounts.id.initialize({
        client_id: clientId,
        callback: ({ credential }) => {
          if (!credential) {
            setError("Google no devolvió un id_token válido.");
            return;
          }
          void handleGoogleCredential(credential);
        },
      });
      window.google.accounts.id.renderButton(container, {
        theme: "outline",
        size: "large",
        type: "standard",
        shape: "rectangular",
        text: "signin_with",
        logo_alignment: "left",
        width: Math.min(container.clientWidth || 360, 360),
      });
      setGoogleStatus("ready");
    };

    if (window.google) {
      loadGoogle();
      return;
    }

    setGoogleStatus("loading");
    const script = document.createElement("script");
    script.src = "https://accounts.google.com/gsi/client";
    script.async = true;
    script.defer = true;
    script.onload = loadGoogle;
    script.onerror = () => setGoogleStatus("failed");
    document.head.appendChild(script);
  }, [handleGoogleCredential, user]);

  function handleLogout() {
    window.google?.accounts.id.disableAutoSelect();
    setAuthToken("");
    localStorage.removeItem("ordibi_user");
    setUser(null);
    setUsers([]);
    setTickets([]);
    setSelectedId(null);
    setComments([]);
    setAttachments([]);
    setNotifications([]);
    setNotificationsNotice("");
    setIsNotificationsOpen(false);
  }

  async function handleCreateTicket(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setIsCreating(true);
    setError("");
    try {
      const ticket = await api.createTicket({
        title: draft.title.trim(),
        description: draft.description.trim(),
        priority: draft.priority,
        assignee_id: draft.assignee_id ? Number(draft.assignee_id) : null,
      });
      setTickets((current) => [ticket, ...current]);
      setSelectedId(ticket.id);
      setDraft(initialDraft);
    } catch (caught) {
      setError(getErrorMessage(caught));
    } finally {
      setIsCreating(false);
    }
  }

  async function handleStatusChange(ticketId: number, status: TicketStatus) {
    setError("");
    try {
      await api.updateTicketStatus(ticketId, status);
      setTickets((current) =>
        current.map((ticket) => (ticket.id === ticketId ? { ...ticket, status, updated_at: new Date().toISOString() } : ticket)),
      );
    } catch (caught) {
      setError(getErrorMessage(caught));
    }
  }

  async function handleAddComment(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedTicket || !commentDraft.trim()) return;
    setError("");
    try {
      const comment = await api.addComment(selectedTicket.id, commentDraft.trim());
      setComments((current) => [...current, comment]);
      setCommentDraft("");
    } catch (caught) {
      setError(getErrorMessage(caught));
    }
  }

  async function handleUpload(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!selectedTicket || !file) return;
    setError("");
    try {
      const attachment = await api.uploadAttachment(selectedTicket.id, file);
      setAttachments((current) => [...current, attachment]);
    } catch (caught) {
      setError(getErrorMessage(caught));
    } finally {
      event.target.value = "";
    }
  }

  async function handleDownload(attachmentId: number) {
    try {
      const { download_url } = await api.downloadAttachment(attachmentId);
      window.open(download_url, "_blank", "noopener,noreferrer");
    } catch (caught) {
      setError(getErrorMessage(caught));
    }
  }

  async function handleDeleteAttachment(attachmentId: number) {
    try {
      await api.deleteAttachment(attachmentId);
      setAttachments((current) => current.filter((attachment) => attachment.id !== attachmentId));
    } catch (caught) {
      setError(getErrorMessage(caught));
    }
  }

  async function handleAskAssistant(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!assistantDraft.trim()) return;
    const prompt = assistantDraft.trim();
    setAssistantDraft("");
    setIsAssistantLoading(true);
    setError("");
    try {
      const response = await api.askAssistant(prompt);
      setAssistantHistory((current) => [{ prompt, response }, ...current]);
      if (response.operations.length > 0) {
        void loadWorkspace();
      }
    } catch (caught) {
      setError(getErrorMessage(caught));
      setAssistantDraft(prompt);
    } finally {
      setIsAssistantLoading(false);
    }
  }

  function applySearch(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void loadTickets();
  }

  if (!user) {
    return (
      <main className="auth-shell">
        <section className="auth-panel">
          <div className="brand-mark">
            <TicketIcon size={34} />
          </div>
          <h1>Ordibi Tickets</h1>
          <p>Centro de soporte para crear, priorizar y resolver tickets del equipo.</p>

          <div id="google-signin" className="google-slot" />

          {isAuthenticating && <p className="auth-hint">Validando sesión con el backend...</p>}
          {googleStatus === "loading" && <p className="auth-hint">Cargando botón de Google...</p>}
          {googleStatus === "missing-client" && (
            <p className="error">Configura VITE_GOOGLE_CLIENT_ID para mostrar el botón de Google.</p>
          )}
          {googleStatus === "failed" && <p className="error">No se pudo cargar el inicio de sesión de Google.</p>}

          <StatusPill status={apiStatus} />
          {error && <p className="error">{error}</p>}
        </section>
      </main>
    );
  }

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div className="sidebar-brand">
          <div className="brand-mark small">
            <TicketIcon size={22} />
          </div>
          <div>
            <strong>Ordibi</strong>
            <span>Ticketing</span>
          </div>
        </div>

        <nav className="status-nav" aria-label="Estados">
          {stats.map(({ status, count }) => (
            <button
              key={status}
              className={filters.status === status ? "active" : ""}
              onClick={() => setFilters((current) => ({ ...current, status: current.status === status ? "" : status }))}
            >
              <Circle size={12} className={`dot ${status.toLowerCase()}`} />
              <span>{statusLabels[status]}</span>
              <strong>{count}</strong>
            </button>
          ))}
        </nav>

        <div className="profile">
          {user.avatar_url ? <img src={user.avatar_url} alt="" /> : <UserRound size={28} />}
          <div>
            <strong>{user.full_name}</strong>
            <span>{user.email}</span>
          </div>
          <button className="icon-button" onClick={handleLogout} title="Cerrar sesión" aria-label="Cerrar sesión">
            <LogOut size={18} />
          </button>
        </div>
      </aside>

      <section className="workspace">
        <header className="topbar">
          <div>
            <span className="eyebrow">Mesa de ayuda</span>
            <h1>Tickets</h1>
          </div>
          <div className="topbar-actions">
            <NotificationsPanel
              notifications={notifications}
              status={notificationsStatus}
              notice={notificationsNotice}
              unreadCount={unreadNotifications}
              isOpen={isNotificationsOpen}
              onToggle={() => setIsNotificationsOpen((current) => !current)}
              onMarkAllRead={() =>
                setNotifications((current) =>
                  current.map((notification) => ({
                    ...notification,
                    read_at: notification.read_at ?? new Date().toISOString(),
                  })),
                )
              }
              onSelectTicket={(ticketId) => {
                setSelectedId(ticketId);
                setIsNotificationsOpen(false);
              }}
            />
            <StatusPill status={apiStatus} />
            <button className="ghost-button" onClick={() => void loadWorkspace()} disabled={isLoading}>
              <RefreshCw size={17} />
              Actualizar
            </button>
          </div>
        </header>

        {error && <div className="notice">{error}</div>}

        <section className="content-grid">
          <div className="ticket-column">
            <form className="filters" onSubmit={applySearch}>
              <div className="search-field">
                <Search size={18} />
                <input
                  value={filters.search}
                  onChange={(event) => setFilters((current) => ({ ...current, search: event.target.value }))}
                  placeholder="Buscar tickets"
                />
              </div>
              <select
                value={filters.priority}
                onChange={(event) => setFilters((current) => ({ ...current, priority: event.target.value as TicketPriority | "" }))}
              >
                <option value="">Prioridad</option>
                {priorities.map((priority) => (
                  <option key={priority} value={priority}>
                    {priorityLabels[priority]}
                  </option>
                ))}
              </select>
              <select
                value={filters.assignee_id}
                onChange={(event) => setFilters((current) => ({ ...current, assignee_id: event.target.value }))}
              >
                <option value="">Asignado a</option>
                {users.map((member) => (
                  <option key={member.id} value={member.id}>
                    {member.full_name}
                  </option>
                ))}
              </select>
              <button type="submit" className="icon-button wide" title="Filtrar" aria-label="Filtrar">
                <Filter size={18} />
              </button>
            </form>

            <form className="create-ticket" onSubmit={handleCreateTicket}>
              <div className="form-title">
                <Plus size={18} />
                <strong>Nuevo ticket</strong>
              </div>
              <input
                value={draft.title}
                onChange={(event) => setDraft((current) => ({ ...current, title: event.target.value }))}
                placeholder="Título"
                minLength={3}
                maxLength={150}
                required
              />
              <textarea
                value={draft.description}
                onChange={(event) => setDraft((current) => ({ ...current, description: event.target.value }))}
                placeholder="Descripción"
                minLength={3}
                required
              />
              <div className="form-row">
                <select
                  value={draft.priority}
                  onChange={(event) => setDraft((current) => ({ ...current, priority: event.target.value as TicketPriority }))}
                >
                  {priorities.map((priority) => (
                    <option key={priority} value={priority}>
                      {priorityLabels[priority]}
                    </option>
                  ))}
                </select>
                <select
                  value={draft.assignee_id}
                  onChange={(event) => setDraft((current) => ({ ...current, assignee_id: event.target.value }))}
                >
                  <option value="">Sin asignar</option>
                  {users.map((member) => (
                    <option key={member.id} value={member.id}>
                      {member.full_name}
                    </option>
                  ))}
                </select>
              </div>
              <button type="submit" disabled={isCreating}>
                <Plus size={17} />
                Crear
              </button>
            </form>

            <div className="ticket-list" aria-live="polite">
              {tickets.map((ticket) => (
                <button
                  key={ticket.id}
                  className={`ticket-card ${selectedTicket?.id === ticket.id ? "selected" : ""}`}
                  onClick={() => setSelectedId(ticket.id)}
                >
                  <div className="ticket-card-head">
                    <span className={`priority ${ticket.priority.toLowerCase()}`}>{priorityLabels[ticket.priority]}</span>
                    <span>{formatDate(ticket.created_at)}</span>
                  </div>
                  <strong>{ticket.title}</strong>
                  <p>{ticket.description}</p>
                  <div className="ticket-card-foot">
                    <span>{statusLabels[ticket.status]}</span>
                    <span>{ticket.assignee_id ? userById.get(ticket.assignee_id)?.full_name ?? `#${ticket.assignee_id}` : "Sin asignar"}</span>
                  </div>
                </button>
              ))}
              {!tickets.length && <div className="empty-state">No hay tickets para los filtros actuales.</div>}
            </div>
          </div>

          <TicketDetail
            ticket={selectedTicket}
            users={userById}
            comments={comments}
            attachments={attachments}
            commentDraft={commentDraft}
            onCommentDraftChange={setCommentDraft}
            onAddComment={handleAddComment}
            onStatusChange={handleStatusChange}
            onUpload={handleUpload}
            onDownload={handleDownload}
            onDeleteAttachment={handleDeleteAttachment}
          />

          <aside className="assistant-panel">
            <div className="panel-heading">
              <Bot size={19} />
              <h2>Asistente</h2>
            </div>
            <form onSubmit={handleAskAssistant} className="assistant-form">
              <textarea
                value={assistantDraft}
                onChange={(event) => setAssistantDraft(event.target.value)}
                placeholder="Pregunta por tickets, prioridades o próximos pasos"
                maxLength={4000}
                disabled={isAssistantLoading}
              />
              <button type="submit" disabled={!assistantDraft.trim() || isAssistantLoading}>
                <Send size={17} />
                {isAssistantLoading ? "Enviando" : "Enviar"}
              </button>
            </form>
            <div className="assistant-history">
              {assistantHistory.map((item, index) => (
                <article key={`${item.prompt}-${index}`} className="assistant-item">
                  <strong>{item.prompt}</strong>
                  <p>{item.response.answer}</p>
                  {item.response.operations.length > 0 && (
                    <div className="operations">
                      {item.response.operations.map((operation) => (
                        <span key={`${operation.operation}-${operation.status}`}>
                          {operation.operation}: {operation.status}
                        </span>
                      ))}
                    </div>
                  )}
                </article>
              ))}
              {!assistantHistory.length && <div className="empty-state compact">Sin conversaciones todavía.</div>}
            </div>
          </aside>
        </section>
      </section>
    </main>
  );
}

function NotificationsPanel({
  notifications,
  status,
  notice,
  unreadCount,
  isOpen,
  onToggle,
  onMarkAllRead,
  onSelectTicket,
}: {
  notifications: NotificationEvent[];
  status: AppSyncConnectionStatus;
  notice: string;
  unreadCount: number;
  isOpen: boolean;
  onToggle: () => void;
  onMarkAllRead: () => void;
  onSelectTicket: (ticketId: number) => void;
}) {
  return (
    <div className="notifications">
      <button
        className="icon-button notification-trigger"
        onClick={onToggle}
        title="Notificaciones"
        aria-label={`Notificaciones${unreadCount ? `, ${unreadCount} sin leer` : ""}`}
        aria-expanded={isOpen}
      >
        <Bell size={18} />
        {unreadCount > 0 && <span className="notification-badge">{unreadCount}</span>}
      </button>

      {isOpen && (
        <section className="notifications-popover">
          <div className="notifications-head">
            <div>
              <h2>Notificaciones</h2>
              <span className={`realtime-status ${status}`}>{getRealtimeStatusLabel(status)}</span>
            </div>
            <button className="icon-button" onClick={onMarkAllRead} title="Marcar como leídas" aria-label="Marcar como leídas">
              <CheckCheck size={17} />
            </button>
          </div>

          {notice && status !== "disabled" && <p className="realtime-notice">{notice}</p>}

          <div className="notifications-list">
            {notifications.map((notification) => (
              <article key={notification.id} className={`notification-item ${notification.read_at ? "" : "unread"}`}>
                <div>
                  <strong>{notification.title}</strong>
                  <span>{formatDate(notification.created_at)}</span>
                </div>
                {notification.message && <p>{notification.message}</p>}
                {notification.ticket_id && (
                  <button className="link-button" onClick={() => onSelectTicket(notification.ticket_id!)}>
                    Ver ticket #{notification.ticket_id}
                  </button>
                )}
              </article>
            ))}

            {!notifications.length && (
              <div className="empty-state compact">
                {status === "disabled" ? "AppSync no está configurado." : "Sin notificaciones nuevas."}
              </div>
            )}
          </div>
        </section>
      )}
    </div>
  );
}

function TicketDetail({
  ticket,
  users,
  comments,
  attachments,
  commentDraft,
  onCommentDraftChange,
  onAddComment,
  onStatusChange,
  onUpload,
  onDownload,
  onDeleteAttachment,
}: {
  ticket: Ticket | null;
  users: Map<number, User>;
  comments: Comment[];
  attachments: Attachment[];
  commentDraft: string;
  onCommentDraftChange: (value: string) => void;
  onAddComment: (event: React.FormEvent<HTMLFormElement>) => void;
  onStatusChange: (ticketId: number, status: TicketStatus) => void;
  onUpload: (event: React.ChangeEvent<HTMLInputElement>) => void;
  onDownload: (attachmentId: number) => void;
  onDeleteAttachment: (attachmentId: number) => void;
}) {
  if (!ticket) {
    return <section className="detail-panel empty-state">Selecciona o crea un ticket.</section>;
  }

  return (
    <section className="detail-panel">
      <div className="detail-head">
        <div>
          <span className={`priority ${ticket.priority.toLowerCase()}`}>{priorityLabels[ticket.priority]}</span>
          <h2>{ticket.title}</h2>
        </div>
        <ChevronRight size={20} />
      </div>

      <p className="description">{ticket.description}</p>

      <div className="meta-grid">
        <Info label="Estado" value={statusLabels[ticket.status]} />
        <Info label="Autor" value={users.get(ticket.author_id)?.full_name ?? `#${ticket.author_id}`} />
        <Info label="Asignado" value={ticket.assignee_id ? users.get(ticket.assignee_id)?.full_name ?? `#${ticket.assignee_id}` : "Sin asignar"} />
        <Info label="Creado" value={formatDate(ticket.created_at)} />
      </div>

      <div className="status-control">
        {statuses.map((status) => (
          <button
            key={status}
            className={ticket.status === status ? "active" : ""}
            onClick={() => onStatusChange(ticket.id, status)}
          >
            {statusLabels[status]}
          </button>
        ))}
      </div>

      <div className="activity-section">
        <div className="panel-heading">
          <MessageSquare size={18} />
          <h3>Comentarios</h3>
        </div>
        <div className="comments">
          {comments.map((comment) => (
            <article key={comment.id} className="comment">
              <strong>{users.get(comment.author_id)?.full_name ?? `#${comment.author_id}`}</strong>
              <p>{comment.body}</p>
              <span>{formatDate(comment.created_at)}</span>
            </article>
          ))}
          {!comments.length && <div className="empty-state compact">Sin comentarios.</div>}
        </div>
        <form className="comment-form" onSubmit={onAddComment}>
          <input
            value={commentDraft}
            onChange={(event) => onCommentDraftChange(event.target.value)}
            placeholder="Escribe un comentario"
            maxLength={2000}
          />
          <button type="submit" disabled={!commentDraft.trim()} aria-label="Enviar comentario" title="Enviar comentario">
            <Send size={17} />
          </button>
        </form>
      </div>

      <div className="activity-section">
        <div className="panel-heading">
          <FileUp size={18} />
          <h3>Adjuntos</h3>
        </div>
        <label className="upload-button">
          <FileUp size={17} />
          Subir archivo
          <input type="file" onChange={onUpload} />
        </label>
        <div className="attachments">
          {attachments.map((attachment) => (
            <div key={attachment.id} className="attachment">
              <div>
                <strong>{attachment.filename}</strong>
                <span>{formatBytes(attachment.size_bytes)}</span>
              </div>
              <button onClick={() => onDownload(attachment.id)} className="icon-button" title="Descargar" aria-label="Descargar">
                <Download size={17} />
              </button>
              <button onClick={() => onDeleteAttachment(attachment.id)} className="icon-button danger" title="Eliminar" aria-label="Eliminar">
                <Trash2 size={17} />
              </button>
            </div>
          ))}
          {!attachments.length && <div className="empty-state compact">Sin adjuntos.</div>}
        </div>
      </div>
    </section>
  );
}

function Info({ label, value }: { label: string; value: string }) {
  return (
    <div className="info">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function StatusPill({ status }: { status: "checking" | "online" | "offline" }) {
  return (
    <span className={`api-pill ${status}`}>
      <Circle size={10} />
      {status === "checking" ? "API" : status === "online" ? "API activa" : "API offline"}
    </span>
  );
}

function getRealtimeStatusLabel(status: AppSyncConnectionStatus) {
  const labels: Record<AppSyncConnectionStatus, string> = {
    disabled: "Realtime sin configurar",
    connecting: "Conectando",
    connected: "Realtime activo",
    reconnecting: "Reconectando",
    error: "Realtime con error",
  };

  return labels[status];
}

function getErrorMessage(error: unknown) {
  return error instanceof Error ? error.message : "Ocurrió un error inesperado.";
}

function formatDate(value: string) {
  return new Intl.DateTimeFormat("es-CO", {
    day: "2-digit",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  }).format(new Date(value));
}

function formatBytes(bytes: number) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}
