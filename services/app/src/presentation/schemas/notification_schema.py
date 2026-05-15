from datetime import datetime

from pydantic import BaseModel

from app.domain.enums.notification_type import NotificationType


class NotificationResponse(BaseModel):
    id: int
    user_id: int
    ticket_id: int | None
    type: NotificationType
    title: str
    message: str
    read_at: datetime | None
    created_at: datetime

    @property
    def is_read(self) -> bool:
        return self.read_at is not None


class UnreadNotificationCountResponse(BaseModel):
    unread_count: int