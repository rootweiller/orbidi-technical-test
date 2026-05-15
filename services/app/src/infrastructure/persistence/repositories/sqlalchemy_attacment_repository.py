from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from database_layer.models.ticket_attachment_model import TicketAttachmentModel

from src.application.ports.attachement_repository import AttachmentRepository
from src.domain.entities.attachment import Attachment


class SQLAlchemyAttachmentRepository(AttachmentRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, attachment: Attachment) -> Attachment:
        model = TicketAttachmentModel(
            ticket_id=attachment.ticket_id,
            uploaded_by_id=attachment.uploaded_by_id,
            filename=attachment.filename,
            content_type=attachment.content_type,
            size_bytes=attachment.size_bytes,
            storage_key=attachment.storage_key,
        )

        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)

        return self._to_entity(model)

    async def get_by_id(self, attachment_id: int) -> Attachment | None:
        stmt = select(TicketAttachmentModel).where(
            TicketAttachmentModel.id == attachment_id,
            )

        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return self._to_entity(model)

    async def list_by_ticket_id(self, ticket_id: int) -> list[Attachment]:
        stmt = (
            select(TicketAttachmentModel)
            .where(TicketAttachmentModel.ticket_id == ticket_id)
            .order_by(TicketAttachmentModel.created_at.desc())
        )

        result = await self.session.execute(stmt)

        return [
            self._to_entity(model)
            for model in result.scalars().all()
        ]

    async def delete(self, attachment_id: int) -> None:
        stmt = delete(TicketAttachmentModel).where(
            TicketAttachmentModel.id == attachment_id,
            )

        await self.session.execute(stmt)

    def _to_entity(self, model: TicketAttachmentModel) -> Attachment:
        return Attachment(
            id=model.id,
            ticket_id=model.ticket_id,
            uploaded_by_id=model.uploaded_by_id,
            filename=model.filename,
            content_type=model.content_type,
            size_bytes=model.size_bytes,
            storage_key=model.storage_key,
            created_at=model.created_at,
        )