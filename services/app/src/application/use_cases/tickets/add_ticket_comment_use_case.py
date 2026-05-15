from src.application.dto.comment_dto import CommentOutput, CreateCommentInput
from src.application.ports.comment_repository import CommentRepository
from src.application.ports.notification_publisher import NotificationPublisher
from src.application.ports.notification_repository import NotificationRepository
from src.application.ports.ticket_respository import TicketRepository

from src.application.ports.unit_of_work import UnitOfWork
from src.application.ports.user_repository import UserRepository
from src.domain.entities.comment import Comment
from src.domain.entities.notification import Notification
from src.domain.enums.notification_type import NotificationType
from src.domain.events.ticket_commented_event import TicketCommentedEvent
from src.domain.exceptions.ticket_exceptions import TicketNotFoundError
from src.domain.exceptions.user_exceptions import UserNotFoundError


class AddTicketCommentUseCase:
    def __init__(
            self,
            comment_repository: CommentRepository,
            ticket_repository: TicketRepository,
            user_repository: UserRepository,
            notification_repository: NotificationRepository,
            notification_publisher: NotificationPublisher,
            unit_of_work: UnitOfWork,
    ) -> None:
        self.comment_repository = comment_repository
        self.ticket_repository = ticket_repository
        self.user_repository = user_repository
        self.notification_repository = notification_repository
        self.notification_publisher = notification_publisher
        self.unit_of_work = unit_of_work

    async def execute(self, data: CreateCommentInput) -> CommentOutput:
        ticket = await self.ticket_repository.get_by_id(data.ticket_id)

        if ticket is None:
            raise TicketNotFoundError(data.ticket_id)

        author = await self.user_repository.get_by_id(data.author_id)

        if author is None:
            raise UserNotFoundError(data.author_id)

        comment = await self.comment_repository.create(
            Comment(
                id=None,
                ticket_id=data.ticket_id,
                author_id=data.author_id,
                body=data.body,
            )
        )

        recipient_ids = {
            ticket.author_id,
            ticket.assignee_id,
        }
        recipient_ids.discard(None)
        recipient_ids.discard(data.author_id)

        for user_id in recipient_ids:
            await self.notification_repository.create(
                Notification(
                    id=None,
                    user_id=user_id,
                    ticket_id=data.ticket_id,
                    type=NotificationType.TICKET_COMMENTED,
                    title="New comment",
                    message=f"A new comment was added to ticket #{data.ticket_id}.",
                )
            )

        await self.unit_of_work.commit()

        await self.notification_publisher.publish(
            TicketCommentedEvent(
                ticket_id=data.ticket_id,
                comment_id=comment.id or 0,
                author_id=data.author_id,
                recipient_ids=[int(user_id) for user_id in recipient_ids],
            )
        )

        return CommentOutput(
            id=comment.id or 0,
            ticket_id=comment.ticket_id,
            author_id=comment.author_id,
            body=comment.body,
            created_at=comment.created_at,
        )