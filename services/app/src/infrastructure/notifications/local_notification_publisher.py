from src.domain.events.base_event import DomainEvent


class LocalNotificationPublisher:
    async def publish(self, event: DomainEvent) -> None:
        return None