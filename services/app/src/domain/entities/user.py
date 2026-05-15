from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class User:
    id: int | None
    google_sub: str
    email: str
    full_name: str
    avatar_url: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
