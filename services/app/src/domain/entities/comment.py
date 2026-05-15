from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class Comment:
    id: int | None
    ticket_id: int
    author_id: int
    body: str
    created_at: datetime | None = None