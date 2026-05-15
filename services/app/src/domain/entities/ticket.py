from dataclasses import dataclass
from datetime import datetime

from src.domain.enums.ticket_priority import TicketPriority
from src.domain.enums.ticket_status import TicketStatus


@dataclass(slots=True)
class Ticket:
    id: int | None
    title: str
    description: str
    author_id: int
    assignee_id: int | None
    status: TicketStatus
    priority: TicketPriority
    created_at: datetime | None = None
    updated_at: datetime | None = None

    def change_status(self, new_status: TicketStatus) -> None:
        if self.status == new_status:
            return

        self.status = new_status

    def reassign(self, assignee_id: int) -> None:
        self.assignee_id = assignee_id

    def is_relevant_for_user(self, user_id: int) -> bool:
        return self.author_id == user_id or self.assignee_id == user_id