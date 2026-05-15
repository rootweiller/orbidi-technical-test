import pytest

from src.application.use_cases.tickets.reassing_ticket_use_case import ReassignTicketUseCase
from src.domain.entities.ticket import Ticket
from src.domain.entities.user import User
from src.domain.enums.ticket_priority import TicketPriority
from src.domain.enums.ticket_status import TicketStatus
from src.domain.events.ticket_assigned_event import TicketAssignedEvent
from src.domain.exceptions.user_exceptions import UserNotFoundError
from tests.fakes import (
    FakeNotificationPublisher,
    FakeNotificationRepository,
    FakeTicketRepository,
    FakeUnitOfWork,
    FakeUserRepository,
)


@pytest.mark.asyncio
async def test_reassign_ticket_success() -> None:
    ticket_repository = FakeTicketRepository()
    user_repository = FakeUserRepository()
    notification_repository = FakeNotificationRepository()
    publisher = FakeNotificationPublisher()
    unit_of_work = FakeUnitOfWork()

    ticket_repository.tickets[1] = Ticket(
        id=1,
        title="Bug",
        description="Something fails",
        author_id=1,
        assignee_id=None,
        status=TicketStatus.OPEN,
        priority=TicketPriority.MEDIUM,
    )

    user_repository.users[2] = User(
        id=2,
        google_sub="sub-2",
        email="assignee@example.com",
        full_name="Assignee User",
    )

    use_case = ReassignTicketUseCase(
        ticket_repository=ticket_repository,
        user_repository=user_repository,
        notification_repository=notification_repository,
        notification_publisher=publisher,
        unit_of_work=unit_of_work,
    )

    await use_case.execute(
        ticket_id=1,
        assignee_id=2,
        actor_id=1,
    )

    ticket = await ticket_repository.get_by_id(1)

    assert ticket is not None
    assert ticket.assignee_id == 2
    assert unit_of_work.committed is True
    assert len(notification_repository.notifications) == 1
    assert isinstance(publisher.published_events[0], TicketAssignedEvent)


@pytest.mark.asyncio
async def test_reassign_ticket_fails_when_assignee_not_found() -> None:
    ticket_repository = FakeTicketRepository()
    ticket_repository.tickets[1] = Ticket(
        id=1,
        title="Bug",
        description="Something fails",
        author_id=1,
        assignee_id=None,
        status=TicketStatus.OPEN,
        priority=TicketPriority.MEDIUM,
    )

    use_case = ReassignTicketUseCase(
        ticket_repository=ticket_repository,
        user_repository=FakeUserRepository(),
        notification_repository=FakeNotificationRepository(),
        notification_publisher=FakeNotificationPublisher(),
        unit_of_work=FakeUnitOfWork(),
    )

    with pytest.raises(UserNotFoundError):
        await use_case.execute(
            ticket_id=1,
            assignee_id=999,
            actor_id=1,
        )