from src.domain.exceptions.base import AppError


class NotificationNotFoundError(AppError):
    status_code = 404

    def __init__(self, notification_id: int) -> None:
        super().__init__(
            f"Notification with id {notification_id} was not found."
        )