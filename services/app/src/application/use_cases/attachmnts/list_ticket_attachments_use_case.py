from src.application.dto.attachement_dto import AttachmentOutput
from src.application.ports.attachement_repository import AttachmentRepository
from src.application.ports.ticket_respository import TicketRepository
from src.domain.exceptions.ticket_exceptions import TicketNotFoundError


class ListTicketAttachmentsUseCase:
    def __init__(
        self,
        attachment_repository: AttachmentRepository,
        ticket_repository: TicketRepository,
    ) -> None:
        self.attachment_repository = attachment_repository
        self.ticket_repository = ticket_repository

    async def execute(self, ticket_id: int) -> list[AttachmentOutput]:
        ticket = await self.ticket_repository.get_by_id(ticket_id)

        if ticket is None:
            raise TicketNotFoundError(ticket_id)

        attachments = await self.attachment_repository.list_by_ticket_id(
            ticket_id,
        )

        return [
            AttachmentOutput(
                id=attachment.id or 0,
                ticket_id=attachment.ticket_id,
                uploaded_by_id=attachment.uploaded_by_id,
                filename=attachment.filename,
                content_type=attachment.content_type,
                size_bytes=attachment.size_bytes,
                created_at=attachment.created_at,
            )
            for attachment in attachments
        ]