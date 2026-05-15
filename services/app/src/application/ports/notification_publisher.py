from typing import Protocol

from src.domain.events.base_event import DomainEvent


class NotificationPublisher(Protocol):
    async def publish(self, event: DomainEvent) -> None:
        ...