from dataclasses import dataclass
from datetime import datetime
from typing import BinaryIO


@dataclass(frozen=True, slots=True)
class UploadAttachmentInput:
    ticket_id: int
    uploaded_by_id: int
    file: BinaryIO
    filename: str
    content_type: str
    size_bytes: int


@dataclass(frozen=True, slots=True)
class AttachmentOutput:
    id: int
    ticket_id: int
    uploaded_by_id: int
    filename: str
    content_type: str
    size_bytes: int
    created_at: datetime


@dataclass(frozen=True, slots=True)
class AttachmentDownloadOutput:
    download_url: str