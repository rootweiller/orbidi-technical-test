from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class Attachment:
    id: int | None
    ticket_id: int
    uploaded_by_id: int
    filename: str
    content_type: str
    size_bytes: int
    storage_key: str
    created_at: datetime | None = None