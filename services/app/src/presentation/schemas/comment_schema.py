from datetime import datetime

from pydantic import BaseModel, Field


class CreateCommentRequest(BaseModel):
    body: str = Field(min_length=1, max_length=2000)


class CommentResponse(BaseModel):
    id: int
    ticket_id: int
    author_id: int
    body: str
    created_at: datetime