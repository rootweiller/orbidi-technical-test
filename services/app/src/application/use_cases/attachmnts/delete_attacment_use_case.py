from src.application.ports.attachement_repository import AttachmentRepository
from src.application.ports.storage_service import StorageService
from src.application.ports.unit_of_work import UnitOfWork
from src.domain.exceptions.attachment_exceptions import AttachmentNotFoundError


class DeleteAttachmentUseCase:
    def __init__(
            self,
            attachment_repository: AttachmentRepository,
            storage_service: StorageService,
            unit_of_work: UnitOfWork,
    ) -> None:
        self.attachment_repository = attachment_repository
        self.storage_service = storage_service
        self.unit_of_work = unit_of_work

    async def execute(
            self,
            attachment_id: int,
            actor_id: int,
    ) -> None:
        attachment = await self.attachment_repository.get_by_id(attachment_id)

        if attachment is None:
            raise AttachmentNotFoundError(attachment_id)

        await self.storage_service.delete(attachment.storage_key)
        await self.attachment_repository.delete(attachment_id)

        await self.unit_of_work.commit()