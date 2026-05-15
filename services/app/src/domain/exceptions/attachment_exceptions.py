from src.domain.exceptions.base import AppError


class AttachmentNotFoundError(AppError):
    status_code = 404

    def __init__(self, attachment_id: int) -> None:
        super().__init__(f"Attachment with id {attachment_id} was not found.")


class AttachmentTooLargeError(AppError):
    status_code = 413

    def __init__(self, max_size_mb: int) -> None:
        super().__init__(f"Attachment size exceeds {max_size_mb} MB.")