from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4


def new_event_id() -> str:
    return str(uuid4())


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True, slots=True)
class DomainEvent:
    event_id: str = field(default_factory=new_event_id, init=False)
    occurred_at: datetime = field(default_factory=utc_now, init=False)