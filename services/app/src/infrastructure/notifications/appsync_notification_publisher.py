from datetime import datetime, timezone
from typing import Any

import httpx

from src.domain.events.base_event import DomainEvent
from src.domain.events.ticket_assigned_event import TicketAssignedEvent
from src.domain.events.ticket_commented_event import TicketCommentedEvent
from src.domain.events.ticket_status_changed_event import TicketStatusChangedEvent


class AppSyncNotificationPublisher:
    def __init__(
        self,
        graphql_endpoint: str,
        api_key: str,
    ) -> None:
        self.graphql_endpoint = graphql_endpoint
        self.api_key = api_key

    async def publish(self, event: DomainEvent) -> None:
        payload = self._event_to_payload(event)

        if payload is None:
            return

        query = """
        mutation PublishNotification($input: PublishNotificationInput!) {
          publishNotification(input: $input) {
            id
            userId
            ticketId
            type
            title
            message
            createdAt
          }
        }
        """

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                self.graphql_endpoint,
                headers={
                    "Content-Type": "application/json",
                    "x-api-key": self.api_key,
                },
                json={
                    "query": query,
                    "variables": {
                        "input": payload,
                    },
                },
            )

        response.raise_for_status()

        data = response.json()

        if "errors" in data:
            raise RuntimeError(data["errors"])

    def _event_to_payload(
        self,
        event: DomainEvent,
    ) -> dict[str, Any] | None:
        if isinstance(event, TicketAssignedEvent):
            return {
                "id": str(event.notification_id or event.event_id),
                "userId": str(event.assignee_id),
                "ticketId": str(event.ticket_id),
                "type": "TICKET_ASSIGNED",
                "title": "Ticket assigned",
                "message": f"You have been assigned to ticket #{event.ticket_id}.",
                "createdAt": self._format_datetime(event.occurred_at),
            }

        if isinstance(event, TicketCommentedEvent):
            return {
                "id": str(event.event_id),
                "userId": str(event.author_id),
                "ticketId": str(event.ticket_id),
                "type": "TICKET_COMMENTED",
                "title": "New comment",
                "message": f"A new comment was added to ticket #{event.ticket_id}.",
                "createdAt": self._format_datetime(event.occurred_at),
            }

        if isinstance(event, TicketStatusChangedEvent):
            return {
                "id": str(event.event_id),
                "userId": str(event.actor_id),
                "ticketId": str(event.ticket_id),
                "type": "TICKET_STATUS_CHANGED",
                "title": "Ticket status changed",
                "message": (
                    f"Ticket #{event.ticket_id} changed from "
                    f"{event.old_status.value} to {event.new_status.value}."
                ),
                "createdAt": self._format_datetime(event.occurred_at),
            }

        return None

    def _format_datetime(self, value: datetime) -> str:
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)

        return value.isoformat()