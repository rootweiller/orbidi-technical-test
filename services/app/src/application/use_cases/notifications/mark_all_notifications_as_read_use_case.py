from src.application.ports.notification_repository import NotificationRepository
from src.application.ports.unit_of_work import UnitOfWork


class MarkAllNotificationsAsReadUseCase:
    def __init__(
            self,
            notification_repository: NotificationRepository,
            unit_of_work: UnitOfWork,
    ) -> None:
        self.notification_repository = notification_repository
        self.unit_of_work = unit_of_work

    async def execute(self, user_id: int) -> None:
        await self.notification_repository.mark_all_as_read_by_user_id(user_id)
        await self.unit_of_work.commit()