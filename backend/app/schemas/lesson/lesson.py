from datetime import datetime
from uuid import UUID
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator


class LessonCreateRequest(BaseModel):
    title: str = Field(..., max_length=255)
    is_preview: bool = False


class LessonUpdateRequest(BaseModel):
    title: str | None = Field(None, max_length=255)
    is_preview: bool | None = None


class LessonReorderItem(BaseModel):
    lesson_id: UUID
    sort_order: int = Field(..., ge=1)


class LessonReorderRequest(BaseModel):
    lessons: list[LessonReorderItem]


class LessonResponse(BaseModel):
    lesson_id: UUID
    section_id: UUID
    title: str
    is_preview: bool
    sort_order: int
    content_type: str | None = None
    created_at: datetime
    updated_at: datetime | None

    model_config = ConfigDict(from_attributes=True)

    @model_validator(mode="before")
    @classmethod
    def compute_content_type(cls, data: Any) -> Any:
        if isinstance(data, dict):
            return data
        
        content_type = None
        
        lesson_videos = getattr(data, "lesson_videos", None)
        has_active_video = lesson_videos and any(not v.is_deleted for v in lesson_videos)
        
        lesson_articles = getattr(data, "lesson_articles", None)
        has_active_article = lesson_articles and any(not a.is_deleted for a in lesson_articles)
        
        if has_active_video:
            content_type = "video"
        elif has_active_article:
            content_type = "article"
            
        return {
            "lesson_id": getattr(data, "lesson_id", None),
            "section_id": getattr(data, "section_id", None),
            "title": getattr(data, "title", None),
            "is_preview": getattr(data, "is_preview", None),
            "sort_order": getattr(data, "sort_order", None),
            "content_type": content_type,
            "created_at": getattr(data, "created_at", None),
            "updated_at": getattr(data, "updated_at", None),
        }


class MessageResponse(BaseModel):
    message: str
