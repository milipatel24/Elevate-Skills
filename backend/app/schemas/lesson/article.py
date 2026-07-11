from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ArticleCreateRequest(BaseModel):
    content: str


class ArticleUpdateRequest(BaseModel):
    content: str | None = None


class ArticleResponse(BaseModel):
    article_id: UUID
    lesson_id: UUID
    content: str
    created_at: datetime
    updated_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
