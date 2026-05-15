from src.application.dto.attachement_dto import AttachmentDownloadOutput
from src.application.ports.attachement_repository import AttachmentRepository
from src.application.ports.storage_service import StorageService
from src.domain.exceptions.attachment_exceptions import AttachmentNotFoundError


class DownloadAttachmentUseCase:
    def __init__(
            self,
            attachment_repository: AttachmentRepository,
            storage_service: StorageService,
    ) -> None:
        self.attachment_repository = attachment_repository
        self.storage_service = storage_service

    async def execute(self, attachment_id: int) -> AttachmentDownloadOutput:
        attachment = await self.attachment_repository.get_by_id(attachment_id)

        if attachment is None:
            raise AttachmentNotFoundError(attachment_id)

        download_url = await self.storage_service.get_download_url(
            attachment.storage_key,
        )

        return AttachmentDownloadOutput(download_url=download_url)