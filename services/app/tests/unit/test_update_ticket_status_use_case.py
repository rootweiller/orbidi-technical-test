import pytest

from src.application.use_cases.tickets.update_ticket_status_use_case import (
    UpdateTicketStatusUseCase,
)
from src.domain.entities.ticket import Ticket
from src.domain.enums.ticket_priority import TicketPriority
from src.domain.enums.ticket_status import TicketStatus
from src.domain.exceptions.ticket_exceptions import TicketNotFoundError
from src.domain.events.ticket_status_changed_event import (
    TicketStatusChangedEvent,
)
from tests.fakes import (
    FakeNotificationPublisher,
    FakeNotificationRepository,
    FakeTicketRepository,
    FakeUnitOfWork,
)


@pytest.mark.asyncio
async def test_update_ticket_status_success() -> None:
    ticket_repository = FakeTicketRepository()
    notification_repository = FakeNotificationRepository()
    publisher = FakeNotificationPublisher()
    unit_of_work = FakeUnitOfWork()

    ticket_repository.tickets[1] = Ticket(
        id=1,
        title="Bug",
        description="Something fails",
        author_id=1,
        assignee_id=2,
        status=TicketStatus.OPEN,
        priority=TicketPriority.HIGH,
    )

    use_case = UpdateTicketStatusUseCase(
        ticket_repository=ticket_repository,
        notification_repository=notification_repository,
        notification_publisher=publisher,
        unit_of_work=unit_of_work,
    )

    await use_case.execute(
        ticket_id=1,
        new_status=TicketStatus.IN_PROGRESS,
        actor_id=1,
    )

    updated_ticket = await ticket_repository.get_by_id(1)

    assert updated_ticket is not None
    assert updated_ticket.status == TicketStatus.IN_PROGRESS
    assert unit_of_work.committed is True
    assert len(notification_repository.notifications) == 1
    assert len(publisher.published_events) == 1
    assert isinstance(
        publisher.published_events[0],
        TicketStatusChangedEvent,
    )


@pytest.mark.asyncio
async def test_update_ticket_status_fails_when_ticket_not_found() -> None:
    use_case = UpdateTicketStatusUseCase(
        ticket_repository=FakeTicketRepository(),
        notification_repository=FakeNotificationRepository(),
        notification_publisher=FakeNotificationPublisher(),
        unit_of_work=FakeUnitOfWork(),
    )

    with pytest.raises(TicketNotFoundError):
        await use_case.execute(
            ticket_id=999,
            new_status=TicketStatus.CLOSED,
            actor_id=1,
        )