from abc import ABC, abstractmethod

from src.domain.entities.notification import Notification


class NotificationRepository(ABC):
    @abstractmethod
    async def create(self, notification: Notification) -> Notification:
        raise NotImplementedError

    @abstractmethod
    async def list_by_user_id(self, user_id: int) -> list[Notification]:
        raise NotImplementedError

    @abstractmethod
    async def count_unread_by_user_id(self, user_id: int) -> int:
        raise NotImplementedError

    @abstractmethod
    async def mark_as_read(
            self,
            notification_id: int,
            user_id: int,
    ) -> Notification | None:
        raise NotImplementedError

    @abstractmethod
    async def mark_all_as_read_by_user_id(self, user_id: int) -> None:
        raise NotImplementedError