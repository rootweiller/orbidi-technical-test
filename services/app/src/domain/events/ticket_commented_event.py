from dataclasses import dataclass


from src.domain.events.base_event import DomainEvent


@dataclass(frozen=True, slots=True)
class TicketCommentedEvent(DomainEvent):
    ticket_id: int
    comment_id: int
    author_id: int
    recipient_ids: list[int]