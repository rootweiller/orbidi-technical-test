from src.application.dto.notification_dto import UnreadNotificationCountOutput
from src.application.ports.notification_repository import NotificationRepository


class GetUnreadCountUseCase:
    def __init__(
            self,
            notification_repository: NotificationRepository,
    ) -> None:
        self.notification_repository = notification_repository

    async def execute(self, user_id: int) -> UnreadNotificationCountOutput:
        unread_count = await self.notification_repository.count_unread_by_user_id(
            user_id,
        )

        return UnreadNotificationCountOutput(
            unread_count=unread_count,
        )