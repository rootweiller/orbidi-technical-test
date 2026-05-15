from abc import ABC, abstractmethod

from src.domain.entities.comment import Comment


class CommentRepository(ABC):
    @abstractmethod
    async def create(self, comment: Comment) -> Comment:
        raise NotImplementedError

    @abstractmethod
    async def list_by_ticket_id(self, ticket_id: int) -> list[Comment]:
        raise NotImplementedError