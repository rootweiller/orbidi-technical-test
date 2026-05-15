from abc import ABC, abstractmethod

from src.domain.entities.ticket import Ticket
from src.domain.enums.ticket_priority import TicketPriority
from src.domain.enums.ticket_status import TicketStatus


class TicketRepository(ABC):
    @abstractmethod
    async def create(self, ticket: Ticket) -> Ticket:
        raise NotImplementedError

    @abstractmethod
    async def get_by_id(self, ticket_id: int) -> Ticket | None:
        raise NotImplementedError

    @abstractmethod
    async def save(self, ticket: Ticket) -> Ticket:
        raise NotImplementedError

    @abstractmethod
    async def list(
        self,
        status: TicketStatus | None = None,
        priority: TicketPriority | None = None,
        assignee_id: int | None = None,
        author_id: int | None = None,
        search: str | None = None,
    ) -> list[Ticket]:
        raise NotImplementedError