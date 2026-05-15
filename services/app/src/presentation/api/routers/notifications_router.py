from fastapi import APIRouter, Depends, File, UploadFile, status

from src.container import Container
from src.application.dto.attachement_dto import UploadAttachmentInput
from src.presentation.api.deps import get_app_container, CurrentUser, get_current_user
from src.presentation.schemas.attachement_schema import AttachmentResponse, AttachmentDownloadResponse

router = APIRouter()


@router.get(
    "/tickets/{ticket_id}/attachments",
    response_model=list[AttachmentResponse],
    status_code=status.HTTP_200_OK,
)
async def list_ticket_attachments(
        ticket_id: int,
        container: Container = Depends(get_app_container),
) -> list[AttachmentResponse]:
    use_case = container.list_ticket_attachments_use_case()

    attachments = await use_case.execute(ticket_id=ticket_id)

    return [
        AttachmentResponse(
            id=attachment.id,
            ticket_id=attachment.ticket_id,
            uploaded_by_id=attachment.uploaded_by_id,
            filename=attachment.filename,
            content_type=attachment.content_type,
            size_bytes=attachment.size_bytes,
            created_at=attachment.created_at,
        )
        for attachment in attachments
    ]


@router.post(
    "/tickets/{ticket_id}/attachments",
    response_model=AttachmentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_ticket_attachment(
        ticket_id: int,
        file: UploadFile = File(...),
        current_user: CurrentUser = Depends(get_current_user),
        container: Container = Depends(get_app_container),
) -> AttachmentResponse:
    use_case = container.upload_attachment_use_case()

    size_bytes = await _get_upload_file_size(file)

    attachment = await use_case.execute(
        UploadAttachmentInput(
            ticket_id=ticket_id,
            uploaded_by_id=current_user.id,
            file=file.file,
            filename=file.filename or "attachment",
            content_type=file.content_type or "application/octet-stream",
            size_bytes=size_bytes,
        )
    )

    return AttachmentResponse(
        id=attachment.id,
        ticket_id=attachment.ticket_id,
        uploaded_by_id=attachment.uploaded_by_id,
        filename=attachment.filename,
        content_type=attachment.content_type,
        size_bytes=attachment.size_bytes,
        created_at=attachment.created_at,
    )


@router.get(
    "/attachments/{attachment_id}/download",
    response_model=AttachmentDownloadResponse,
    status_code=status.HTTP_200_OK,
)
async def download_attachment(
        attachment_id: int,
        container: Container = Depends(get_app_container),
) -> AttachmentDownloadResponse:
    use_case = container.download_attachment_use_case()

    result = await use_case.execute(attachment_id=attachment_id)

    return AttachmentDownloadResponse(download_url=result.download_url)


@router.delete(
    "/attachments/{attachment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_attachment(
        attachment_id: int,
        current_user: CurrentUser = Depends(get_current_user),
        container: Container = Depends(get_app_container),
) -> None:
    use_case = container.delete_attachment_use_case()

    await use_case.execute(
        attachment_id=attachment_id,
        actor_id=current_user.id,
    )


async def _get_upload_file_size(file: UploadFile) -> int:
    current_position = file.file.tell()
    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(current_position)

    return size