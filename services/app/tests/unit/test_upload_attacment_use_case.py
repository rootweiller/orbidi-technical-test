from io import BytesIO

import pytest

from src.application.dto.attachement_dto import UploadAttachmentInput
from src.application.use_cases.attachmnts.upload_attachment_use_case import UploadAttachmentUseCase
from src.domain.entities.ticket import Ticket
from src.domain.entities.user import User
from src.domain.enums.ticket_priority import TicketPriority
from src.domain.enums.ticket_status import TicketStatus
from src.domain.exceptions.attachment_exceptions import AttachmentTooLargeError
from tests.fakes import (
    FakeAttachmentRepository,
    FakeStorageService,
    FakeTicketRepository,
    FakeUnitOfWork,
    FakeUserRepository,
)


@pytest.mark.asyncio
async def test_upload_attachment_success() -> None:
    attachment_repository = FakeAttachmentRepository()
    ticket_repository = FakeTicketRepository()
    user_repository = FakeUserRepository()
    storage_service = FakeStorageService()
    unit_of_work = FakeUnitOfWork()

    ticket_repository.tickets[1] = Ticket(
        id=1,
        title="Bug",
        description="Something fails",
        author_id=1,
        assignee_id=None,
        status=TicketStatus.OPEN,
        priority=TicketPriority.HIGH,
    )
    user_repository.users[1] = User(
        id=1,
        google_sub="sub-1",
        email="user@example.com",
        full_name="User",
    )

    use_case = UploadAttachmentUseCase(
        attachment_repository=attachment_repository,
        ticket_repository=ticket_repository,
        user_repository=user_repository,
        storage_service=storage_service,
        unit_of_work=unit_of_work,
        max_attachment_size_mb=10,
    )

    result = await use_case.execute(
        UploadAttachmentInput(
            ticket_id=1,
            uploaded_by_id=1,
            file=BytesIO(b"hello"),
            filename="test.txt",
            content_type="text/plain",
            size_bytes=5,
        )
    )

    assert result.id == 1
    assert result.filename == "test.txt"
    assert result.size_bytes == 5
    assert unit_of_work.committed is True


@pytest.mark.asyncio
async def test_upload_attachment_fails_when_file_is_too_large() -> None:
    use_case = UploadAttachmentUseCase(
        attachment_repository=FakeAttachmentRepository(),
        ticket_repository=FakeTicketRepository(),
        user_repository=FakeUserRepository(),
        storage_service=FakeStorageService(),
        unit_of_work=FakeUnitOfWork(),
        max_attachment_size_mb=1,
    )

    with pytest.raises(AttachmentTooLargeError):
        await use_case.execute(
            UploadAttachmentInput(
                ticket_id=1,
                uploaded_by_id=1,
                file=BytesIO(b"x"),
                filename="large.txt",
                content_type="text/plain",
                size_bytes=2 * 1024 * 1024,
            )
        )