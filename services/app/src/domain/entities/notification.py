from dataclasses import dataclass
from datetime import datetime

from src.domain.enums.notification_type import NotificationType


@dataclass(slots=True)
class Notification:
    id: int | None
    user_id: int
    ticket_id: int | None
    type: NotificationType
    title: str
    message: str
    read_at: datetime | None = None
    created_at: datetime | None = None

    @property
    def is_read(self) -> bool:
        return self.read_at is not None