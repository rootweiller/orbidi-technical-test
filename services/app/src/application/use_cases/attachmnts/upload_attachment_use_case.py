from src.application.dto.attachement_dto import UploadAttachmentInput, AttachmentOutput
from src.application.ports.attachement_repository import AttachmentRepository
from src.application.ports.storage_service import StorageService
from src.application.ports.ticket_respository import TicketRepository
from src.application.ports.unit_of_work import UnitOfWork
from src.application.ports.user_repository import UserRepository
from src.domain.entities.attachment import Attachment
from src.domain.exceptions.attachment_exceptions import AttachmentTooLargeError
from src.domain.exceptions.ticket_exceptions import TicketNotFoundError
from src.domain.exceptions.user_exceptions import UserNotFoundError


class UploadAttachmentUseCase:
    def __init__(
        self,
        attachment_repository: AttachmentRepository,
        ticket_repository: TicketRepository,
        user_repository: UserRepository,
        storage_service: StorageService,
        unit_of_work: UnitOfWork,
        max_attachment_size_mb: int,
    ) -> None:
        self.attachment_repository = attachment_repository
        self.ticket_repository = ticket_repository
        self.user_repository = user_repository
        self.storage_service = storage_service
        self.unit_of_work = unit_of_work
        self.max_attachment_size_mb = max_attachment_size_mb

    async def execute(
            self,
            data: UploadAttachmentInput,
    ) -> AttachmentOutput:
        max_size_bytes = self.max_attachment_size_mb * 1024 * 1024

        if data.size_bytes > max_size_bytes:
            raise AttachmentTooLargeError(self.max_attachment_size_mb)

        ticket = await self.ticket_repository.get_by_id(data.ticket_id)

        if ticket is None:
            raise TicketNotFoundError(data.ticket_id)

        user = await self.user_repository.get_by_id(data.uploaded_by_id)

        if user is None:
            raise UserNotFoundError(data.uploaded_by_id)

        storage_key = await self.storage_service.upload(
            file=data.file,
            filename=data.filename,
            content_type=data.content_type,
        )

        attachment = await self.attachment_repository.create(
            Attachment(
                id=None,
                ticket_id=data.ticket_id,
                uploaded_by_id=data.uploaded_by_id,
                filename=data.filename,
                content_type=data.content_type,
                size_bytes=data.size_bytes,
                storage_key=storage_key,
            )
        )

        await self.unit_of_work.commit()

        return AttachmentOutput(
            id=attachment.id or 0,
            ticket_id=attachment.ticket_id,
            uploaded_by_id=attachment.uploaded_by_id,
            filename=attachment.filename,
            content_type=attachment.content_type,
            size_bytes=attachment.size_bytes,
            created_at=attachment.created_at,
        )