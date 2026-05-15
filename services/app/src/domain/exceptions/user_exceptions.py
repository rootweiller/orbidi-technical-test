from src.domain.exceptions.base import AppError


class UserNotFoundError(AppError):
    status_code = 404

    def __init__(self, user_id: int) -> None:
        super().__init__(f"User with id {user_id} was not found.")