import pytest

from src.application.dto.comment_dto import CreateCommentInput
from src.application.use_cases.tickets.add_ticket_comment_use_case import AddTicketCommentUseCase

from src.domain.entities.ticket import Ticket
from src.domain.entities.user import User
from src.domain.enums.ticket_priority import TicketPriority
from src.domain.enums.ticket_status import TicketStatus
from src.domain.events.ticket_commented_event import TicketCommentedEvent
from tests.fakes import (
    FakeCommentRepository,
    FakeNotificationPublisher,
    FakeNotificationRepository,
    FakeTicketRepository,
    FakeUnitOfWork,
    FakeUserRepository,
)


@pytest.mark.asyncio
async def test_add_ticket_comment_success() -> None:
    comment_repository = FakeCommentRepository()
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
        assignee_id=2,
        status=TicketStatus.OPEN,
        priority=TicketPriority.HIGH,
    )
    user_repository.users[2] = User(
        id=2,
        google_sub="sub-2",
        email="commenter@example.com",
        full_name="Commenter",
    )

    use_case = AddTicketCommentUseCase(
        comment_repository=comment_repository,
        ticket_repository=ticket_repository,
        user_repository=user_repository,
        notification_repository=notification_repository,
        notification_publisher=publisher,
        unit_of_work=unit_of_work,
    )

    result = await use_case.execute(
        CreateCommentInput(
            ticket_id=1,
            author_id=2,
            body="I am reviewing this ticket.",
        )
    )

    assert result.id == 1
    assert result.body == "I am reviewing this ticket."
    assert unit_of_work.committed is True
    assert len(notification_repository.notifications) == 1
    assert isinstance(publisher.published_events[0], TicketCommentedEvent)