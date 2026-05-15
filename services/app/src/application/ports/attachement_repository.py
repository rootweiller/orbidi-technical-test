from abc import ABC, abstractmethod

from src.domain.entities.attachment import Attachment


class AttachmentRepository(ABC):
    @abstractmethod
    async def create(self, attachment: Attachment) -> Attachment:
        raise NotImplementedError

    @abstractmethod
    async def get_by_id(self, attachment_id: int) -> Attachment | None:
        raise NotImplementedError

    @abstractmethod
    async def list_by_ticket_id(self, ticket_id: int) -> list[Attachment]:
        raise NotImplementedError

    @abstractmethod
    async def delete(self, attachment_id: int) -> None:
        raise NotImplementedError