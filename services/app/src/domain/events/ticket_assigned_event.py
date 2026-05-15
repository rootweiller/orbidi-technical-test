from dataclasses import dataclass

from src.domain.events.base_event import DomainEvent


@dataclass(frozen=True, slots=True)
class TicketAssignedEvent(DomainEvent):
    ticket_id: int
    assignee_id: int
    actor_id: int
    notification_id: int | None = None