from src.application.dto.notification_dto import NotificationOutput
from src.application.ports.notification_repository import NotificationRepository
from src.application.ports.unit_of_work import UnitOfWork
from src.domain.exceptions.notification_exceptions import NotificationNotFoundError


class MarkNotificationAsReadUseCase:
    def __init__(
            self,
            notification_repository: NotificationRepository,
            unit_of_work: UnitOfWork,
    ) -> None:
        self.notification_repository = notification_repository
        self.unit_of_work = unit_of_work

    async def execute(
        self,
        notification_id: int,
        user_id: int,
    ) -> NotificationOutput:
        notification = await self.notification_repository.mark_as_read(
            notification_id=notification_id,
            user_id=user_id,
        )

        if notification is None:
            raise NotificationNotFoundError(notification_id)

        await self.unit_of_work.commit()

        return NotificationOutput(
            id=notification.id or 0,
            user_id=notification.user_id,
            ticket_id=notification.ticket_id,
            type=notification.type,
            title=notification.title,
            message=notification.message,
            read_at=notification.read_at,
            created_at=notification.created_at,
        )