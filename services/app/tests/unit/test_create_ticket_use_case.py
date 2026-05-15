import pytest

from src.application.dto.ticket_dto import CreateTicketInput
from src.application.use_cases.tickets.create_ticket_use_case import (
    CreateTicketUseCase,
)
from src.domain.entities.user import User
from src.domain.enums.ticket_priority import TicketPriority
from src.domain.enums.ticket_status import TicketStatus
from src.domain.exceptions.user_exceptions import UserNotFoundError
from tests.fakes import (
    FakeTicketRepository,
    FakeUnitOfWork,
    FakeUserRepository,
)


@pytest.mark.asyncio
async def test_create_ticket_success() -> None:
    user_repository = FakeUserRepository()
    ticket_repository = FakeTicketRepository()
    unit_of_work = FakeUnitOfWork()

    user_repository.users[1] = User(
        id=1,
        google_sub="google-sub",
        email="user@example.com",
        full_name="Test User",
    )

    use_case = CreateTicketUseCase(
        ticket_repository=ticket_repository,
        user_repository=user_repository,
        unit_of_work=unit_of_work,
    )

    result = await use_case.execute(
        CreateTicketInput(
            title="Login fails",
            description="Google login is not working.",
            priority=TicketPriority.HIGH,
            assignee_id=None,
            author_id=1,
        )
    )

    assert result.id == 1
    assert result.title == "Login fails"
    assert result.status == TicketStatus.OPEN
    assert result.priority == TicketPriority.HIGH
    assert unit_of_work.committed is True


@pytest.mark.asyncio
async def test_create_ticket_fails_when_author_does_not_exist() -> None:
    use_case = CreateTicketUseCase(
        ticket_repository=FakeTicketRepository(),
        user_repository=FakeUserRepository(),
        unit_of_work=FakeUnitOfWork(),
    )

    with pytest.raises(UserNotFoundError):
        await use_case.execute(
            CreateTicketInput(
                title="Login fails",
                description="Google login is not working.",
                priority=TicketPriority.HIGH,
                assignee_id=None,
                author_id=999,
            )
        )