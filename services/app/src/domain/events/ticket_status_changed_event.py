from dataclasses import dataclass

from src.domain.enums.ticket_status import TicketStatus
from src.domain.events.base_event import DomainEvent


@dataclass(frozen=True, slots=True)
class TicketStatusChangedEvent(DomainEvent):
    ticket_id: int
    actor_id: int
    old_status: TicketStatus
    new_status: TicketStatus
    recipient_ids: list[int]