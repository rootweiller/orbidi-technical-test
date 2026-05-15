from src.application.dto.notification_dto import NotificationOutput
from src.application.ports.notification_repository import NotificationRepository


class ListNotificationsUseCase:
    def __init__(
            self,
            notification_repository: NotificationRepository,
    ) -> None:
        self.notification_repository = notification_repository

    async def execute(self, user_id: int) -> list[NotificationOutput]:
        notifications = await self.notification_repository.list_by_user_id(
            user_id,
        )

        return [
            NotificationOutput(
                id=notification.id or 0,
                user_id=notification.user_id,
                ticket_id=notification.ticket_id,
                type=notification.type,
                title=notification.title,
                message=notification.message,
                read_at=notification.read_at,
                created_at=notification.created_at,
            )
            for notification in notifications
        ]