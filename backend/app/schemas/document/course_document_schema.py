from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.enums import DocumentProcessingStatusEnum


class CourseDocumentResponse(BaseModel):
    """Course document metadata response."""

    model_config = ConfigDict(from_attributes=True)

    document_id: UUID
    course_id: UUID
    uploaded_by: UUID
    file_name: str
    file_url: str
    file_size_kb: int | None
    processing_status: DocumentProcessingStatusEnum
    processed_at: datetime | None
    created_at: datetime


class CourseDocumentListResponse(BaseModel):
    """List of course documents."""

    items: list[CourseDocumentResponse]
