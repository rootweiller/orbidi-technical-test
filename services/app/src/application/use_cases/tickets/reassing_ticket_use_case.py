from src.application.ports.notification_publisher import NotificationPublisher
from src.application.ports.notification_repository import NotificationRepository
from src.application.ports.ticket_respository import TicketRepository
from src.application.ports.unit_of_work import UnitOfWork
from src.application.ports.user_repository import UserRepository
from src.domain.entities.notification import Notification
from src.domain.enums.notification_type import NotificationType
from src.domain.events.ticket_assigned_event import TicketAssignedEvent
from src.domain.exceptions.ticket_exceptions import TicketNotFoundError
from src.domain.exceptions.user_exceptions import UserNotFoundError


class ReassignTicketUseCase:
    def __init__(
        self,
        ticket_repository: TicketRepository,
        user_repository: UserRepository,
        notification_repository: NotificationRepository,
        notification_publisher: NotificationPublisher,
        unit_of_work: UnitOfWork,
    ) -> None:
        self.ticket_repository = ticket_repository
        self.user_repository = user_repository
        self.notification_repository = notification_repository
        self.notification_publisher = notification_publisher
        self.unit_of_work = unit_of_work

    async def execute(
        self,
        ticket_id: int,
        assignee_id: int,
        actor_id: int,
    ) -> None:
        ticket = await self.ticket_repository.get_by_id(ticket_id)

        if ticket is None:
            raise TicketNotFoundError(ticket_id)

        assignee = await self.user_repository.get_by_id(assignee_id)

        if assignee is None:
            raise UserNotFoundError(assignee_id)

        ticket.reassign(assignee_id)

        await self.ticket_repository.save(ticket)

        notification = await self.notification_repository.create(
            Notification(
                id=None,
                user_id=assignee_id,
                ticket_id=ticket_id,
                type=NotificationType.TICKET_ASSIGNED,
                title="Ticket assigned",
                message=f"You have been assigned to ticket #{ticket_id}.",
            )
        )

        await self.unit_of_work.commit()

        await self.notification_publisher.publish(
            TicketAssignedEvent(
                ticket_id=ticket_id,
                assignee_id=assignee_id,
                actor_id=actor_id,
                notification_id=notification.id,
            )
        )