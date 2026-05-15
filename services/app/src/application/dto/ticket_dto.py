from dataclasses import dataclass
from datetime import datetime

from src.domain.enums.ticket_priority import TicketPriority
from src.domain.enums.ticket_status import TicketStatus


@dataclass(frozen=True, slots=True)
class CreateTicketInput:
    title: str
    description: str
    priority: TicketPriority
    assignee_id: int | None
    author_id: int


@dataclass(frozen=True, slots=True)
class TicketOutput:
    id: int
    title: str
    description: str
    author_id: int
    assignee_id: int | None
    status: TicketStatus
    priority: TicketPriority
    created_at: datetime
    updated_at: datetime | None