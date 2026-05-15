from datetime import datetime

from pydantic import BaseModel


class AttachmentResponse(BaseModel):
    id: int
    ticket_id: int
    uploaded_by_id: int
    filename: str
    content_type: str
    size_bytes: int
    created_at: datetime


class AttachmentDownloadResponse(BaseModel):
    download_url: str