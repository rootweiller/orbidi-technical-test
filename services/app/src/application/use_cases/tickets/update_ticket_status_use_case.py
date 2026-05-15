from src.application.ports.notification_publisher import NotificationPublisher
from src.application.ports.notification_repository import NotificationRepository
from src.application.ports.ticket_respository import TicketRepository
from src.application.ports.unit_of_work import UnitOfWork
from src.domain.entities.notification import Notification
from src.domain.enums.notification_type import NotificationType
from src.domain.enums.ticket_status import TicketStatus
from src.domain.events.ticket_status_changed_event import TicketStatusChangedEvent
from src.domain.exceptions.ticket_exceptions import TicketNotFoundError


class UpdateTicketStatusUseCase:
    def __init__(
        self,
        ticket_repository: TicketRepository,
        notification_repository: NotificationRepository,
        notification_publisher: NotificationPublisher,
        unit_of_work: UnitOfWork,
    ) -> None:
        self.ticket_repository = ticket_repository
        self.notification_repository = notification_repository
        self.notification_publisher = notification_publisher
        self.unit_of_work = unit_of_work

    async def execute(
            self,
            ticket_id: int,
            new_status: TicketStatus,
            actor_id: int,
    ) -> None:
        ticket = await self.ticket_repository.get_by_id(ticket_id)

        if ticket is None:
            raise TicketNotFoundError(ticket_id)

        old_status = ticket.status
        ticket.change_status(new_status)

        await self.ticket_repository.save(ticket)

        recipient_ids = {
            ticket.author_id,
            ticket.assignee_id,
        }
        recipient_ids.discard(None)
        recipient_ids.discard(actor_id)

        for user_id in recipient_ids:
            await self.notification_repository.create(
                Notification(
                    id=None,
                    user_id=int(user_id),
                    ticket_id=ticket_id,
                    type=NotificationType.TICKET_STATUS_CHANGED,
                    title="Ticket status changed",
                    message=(
                        f"Ticket #{ticket_id} changed from "
                        f"{old_status.value} to {new_status.value}."
                    ),
                )
            )

        await self.unit_of_work.commit()

        await self.notification_publisher.publish(
            TicketStatusChangedEvent(
                ticket_id=ticket_id,
                actor_id=actor_id,
                old_status=old_status,
                new_status=new_status,
                recipient_ids=[int(user_id) for user_id in recipient_ids],
            )
        )