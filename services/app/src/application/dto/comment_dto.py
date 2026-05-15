from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class CreateCommentInput:
    ticket_id: int
    author_id: int
    body: str


@dataclass(frozen=True, slots=True)
class CommentOutput:
    id: int
    ticket_id: int
    author_id: int
    body: str
    created_at: datetime