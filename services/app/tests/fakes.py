from datetime import datetime, timezone

from src.application.ports.attachement_repository import AttachmentRepository
from src.application.ports.comment_repository import CommentRepository
from src.application.ports.notification_repository import NotificationRepository
from src.application.ports.ticket_respository import TicketRepository

from src.application.ports.unit_of_work import UnitOfWork
from src.application.ports.user_repository import UserRepository
from src.domain.entities.attachment import Attachment
from src.domain.entities.comment import Comment
from src.domain.entities.notification import Notification
from src.domain.entities.ticket import Ticket
from src.domain.entities.user import User
from src.domain.enums.ticket_priority import TicketPriority
from src.domain.enums.ticket_status import TicketStatus
from src.domain.events.base_event import DomainEvent


class FakeUnitOfWork(UnitOfWork):
    def __init__(self) -> None:
        self.committed = False
        self.rolled_back = False

    async def __aenter__(self) -> "FakeUnitOfWork":
        return self

    async def __aexit__(self, exc_type, exc, traceback) -> None:
        if exc_type:
            await self.rollback()

    async def commit(self) -> None:
        self.committed = True

    async def rollback(self) -> None:
        self.rolled_back = True


class FakeNotificationPublisher:
    def __init__(self) -> None:
        self.published_events: list[DomainEvent] = []

    async def publish(self, event: DomainEvent) -> None:
        self.published_events.append(event)


class FakeUserRepository(UserRepository):
    def __init__(self) -> None:
        self.users: dict[int, User] = {}

    async def get_by_id(self, user_id: int) -> User | None:
        return self.users.get(user_id)

    async def get_by_email(self, email: str) -> User | None:
        return next(
            (user for user in self.users.values() if user.email == email),
            None,
        )

    async def get_by_google_sub(self, google_sub: str) -> User | None:
        return next(
            (
                user
                for user in self.users.values()
                if user.google_sub == google_sub
            ),
            None,
        )

    async def create(self, user: User) -> User:
        user_id = len(self.users) + 1
        created = User(
            id=user_id,
            google_sub=user.google_sub,
            email=user.email,
            full_name=user.full_name,
            avatar_url=user.avatar_url,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        self.users[user_id] = created
        return created

    async def list(self) -> list[User]:
        return list(self.users.values())


class FakeTicketRepository(TicketRepository):
    def __init__(self) -> None:
        self.tickets: dict[int, Ticket] = {}

    async def create(self, ticket: Ticket) -> Ticket:
        ticket_id = len(self.tickets) + 1
        created = Ticket(
            id=ticket_id,
            title=ticket.title,
            description=ticket.description,
            author_id=ticket.author_id,
            assignee_id=ticket.assignee_id,
            status=ticket.status,
            priority=ticket.priority,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        self.tickets[ticket_id] = created
        return created

    async def get_by_id(self, ticket_id: int) -> Ticket | None:
        return self.tickets.get(ticket_id)

    async def save(self, ticket: Ticket) -> Ticket:
        if ticket.id is None:
            raise ValueError("Ticket must have id.")

        updated = Ticket(
            id=ticket.id,
            title=ticket.title,
            description=ticket.description,
            author_id=ticket.author_id,
            assignee_id=ticket.assignee_id,
            status=ticket.status,
            priority=ticket.priority,
            created_at=ticket.created_at,
            updated_at=datetime.now(timezone.utc),
        )
        self.tickets[ticket.id] = updated
        return updated

    async def list(
            self,
            status: TicketStatus | None = None,
            priority: TicketPriority | None = None,
            assignee_id: int | None = None,
            author_id: int | None = None,
            search: str | None = None,
    ) -> list[Ticket]:
        tickets = list(self.tickets.values())

        if status is not None:
            tickets = [ticket for ticket in tickets if ticket.status == status]

        if priority is not None:
            tickets = [
                ticket for ticket in tickets if ticket.priority == priority
            ]

        if assignee_id is not None:
            tickets = [
                ticket for ticket in tickets
                if ticket.assignee_id == assignee_id
            ]

        if author_id is not None:
            tickets = [
                ticket for ticket in tickets if ticket.author_id == author_id
            ]

        if search:
            normalized = search.lower()
            tickets = [
                ticket
                for ticket in tickets
                if normalized in ticket.title.lower()
                   or normalized in ticket.description.lower()
            ]

        return tickets


class FakeNotificationRepository(NotificationRepository):
    def __init__(self) -> None:
        self.notifications: dict[int, Notification] = {}

    async def create(self, notification: Notification) -> Notification:
        notification_id = len(self.notifications) + 1
        created = Notification(
            id=notification_id,
            user_id=notification.user_id,
            ticket_id=notification.ticket_id,
            type=notification.type,
            title=notification.title,
            message=notification.message,
            read_at=notification.read_at,
            created_at=datetime.now(timezone.utc),
        )
        self.notifications[notification_id] = created
        return created

    async def list_by_user_id(self, user_id: int) -> list[Notification]:
        return [
            notification
            for notification in self.notifications.values()
            if notification.user_id == user_id
        ]

    async def count_unread_by_user_id(self, user_id: int) -> int:
        return len(
            [
                notification
                for notification in self.notifications.values()
                if notification.user_id == user_id
                   and notification.read_at is None
            ]
        )

    async def mark_as_read(
            self,
            notification_id: int,
            user_id: int,
    ) -> Notification | None:
        notification = self.notifications.get(notification_id)

        if notification is None or notification.user_id != user_id:
            return None

        updated = Notification(
            id=notification.id,
            user_id=notification.user_id,
            ticket_id=notification.ticket_id,
            type=notification.type,
            title=notification.title,
            message=notification.message,
            read_at=datetime.now(timezone.utc),
            created_at=notification.created_at,
        )

        self.notifications[notification_id] = updated
        return updated

    async def mark_all_as_read_by_user_id(self, user_id: int) -> None:
        for notification_id, notification in list(self.notifications.items()):
            if notification.user_id == user_id:
                self.notifications[notification_id] = Notification(
                    id=notification.id,
                    user_id=notification.user_id,
                    ticket_id=notification.ticket_id,
                    type=notification.type,
                    title=notification.title,
                    message=notification.message,
                    read_at=datetime.now(timezone.utc),
                    created_at=notification.created_at,
                )


class FakeCommentRepository(CommentRepository):
    def __init__(self) -> None:
        self.comments: dict[int, Comment] = {}

    async def create(self, comment: Comment) -> Comment:
        comment_id = len(self.comments) + 1
        created = Comment(
            id=comment_id,
            ticket_id=comment.ticket_id,
            author_id=comment.author_id,
            body=comment.body,
            created_at=datetime.now(timezone.utc),
        )
        self.comments[comment_id] = created
        return created

    async def list_by_ticket_id(self, ticket_id: int) -> list[Comment]:
        return [
            comment
            for comment in self.comments.values()
            if comment.ticket_id == ticket_id
        ]


class FakeAttachmentRepository(AttachmentRepository):
    def __init__(self) -> None:
        self.attachments: dict[int, Attachment] = {}

    async def create(self, attachment: Attachment) -> Attachment:
        attachment_id = len(self.attachments) + 1
        created = Attachment(
            id=attachment_id,
            ticket_id=attachment.ticket_id,
            uploaded_by_id=attachment.uploaded_by_id,
            filename=attachment.filename,
            content_type=attachment.content_type,
            size_bytes=attachment.size_bytes,
            storage_key=attachment.storage_key,
            created_at=datetime.now(timezone.utc),
        )
        self.attachments[attachment_id] = created
        return created

    async def get_by_id(self, attachment_id: int) -> Attachment | None:
        return self.attachments.get(attachment_id)

    async def list_by_ticket_id(self, ticket_id: int) -> list[Attachment]:
        return [
            attachment
            for attachment in self.attachments.values()
            if attachment.ticket_id == ticket_id
        ]

    async def delete(self, attachment_id: int) -> None:
        self.attachments.pop(attachment_id, None)


class FakeStorageService:
    def __init__(self) -> None:
        self.deleted_keys: list[str] = []

    async def upload(self, file, filename: str, content_type: str) -> str:
        return f"fake-storage/{filename}"

    async def delete(self, storage_key: str) -> None:
        self.deleted_keys.append(storage_key)

    async def get_download_url(self, storage_key: str) -> str:
        return f"/storage/uploads/{storage_key}"