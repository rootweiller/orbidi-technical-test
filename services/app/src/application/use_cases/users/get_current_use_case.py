from src.application.ports.user_repository import UserRepository
from src.domain.entities.user import User
from src.domain.exceptions.user_exceptions import UserNotFoundError


class GetCurrentUserUseCase:
    def __init__(self, user_repository: UserRepository) -> None:
        self.user_repository = user_repository

    async def execute(self, user_id: int) -> User:
        user = await self.user_repository.get_by_id(user_id)

        if user is None:
            raise UserNotFoundError(user_id)

        return user