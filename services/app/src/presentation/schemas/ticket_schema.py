from datetime import datetime

from pydantic import BaseModel, Field

from src.domain.enums.ticket_priority import TicketPriority
from src.domain.enums.ticket_status import TicketStatus


class CreateTicketRequest(BaseModel):
    title: str = Field(min_length=3, max_length=150)
    description: str = Field(min_length=3)
    priority: TicketPriority
    assignee_id: int | None = None


class UpdateTicketStatusRequest(BaseModel):
    status: TicketStatus


class ReassignTicketRequest(BaseModel):
    assignee_id: int


class TicketResponse(BaseModel):
    id: int
    title: str
    description: str
    author_id: int
    assignee_id: int | None
    status: TicketStatus
    priority: TicketPriority
    created_at: datetime
    updated_at: datetime | None