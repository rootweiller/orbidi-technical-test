from src.application.ports.user_repository import UserRepository
from src.domain.entities.user import User


class ListUsersUseCase:
    def __init__(self, user_repository: UserRepository) -> None:
        self.user_repository = user_repository

    async def execute(self) -> list[User]:
        return await self.user_repository.list()