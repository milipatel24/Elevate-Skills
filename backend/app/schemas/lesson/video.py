from datetime import datetime
from uuid import UUID

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class VideoCreateRequest(BaseModel):
    video_source: str | None = None
    video_url: str
    file_size_mb: int | None = None
    thumbnail_url: str | None = None
    duration_seconds: int | None = None
    processing_status: Literal["pending", "processing", "ready", "failed"] = "pending"


class VideoUpdateRequest(BaseModel):
    video_source: str | None = None
    video_url: str | None = None
    file_size_mb: int | None = None
    thumbnail_url: str | None = None
    duration_seconds: int | None = None
    processing_status: Literal["pending", "processing", "ready", "failed"] | None = None


class VideoResponse(BaseModel):
    video_id: UUID
    lesson_id: UUID
    video_source: str | None
    video_url: str
    sort_order: int
    file_size_mb: int | None
    thumbnail_url: str | None
    duration_seconds: int | None
    processing_status: str
    created_at: datetime
    updated_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
