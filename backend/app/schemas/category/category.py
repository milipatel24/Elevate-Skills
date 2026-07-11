from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import CategoryStatusEnum

from app.schemas.common.pagination import PaginationMeta


class CategoryCreateRequest(BaseModel):
    category_name: str = Field(..., min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=1000)


class CategoryUpdateRequest(BaseModel):
    category_name: str | None = Field(default=None, min_length=2, max_length=100)
    description:  str | None = Field(default=None, max_length=1000)


class CategoryStatusUpdateRequest(BaseModel):
    status: CategoryStatusEnum


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    category_id: UUID
    category_name: str
    description: str | None
    status: CategoryStatusEnum

    created_at: datetime
    created_by: UUID | None

    updated_at: datetime | None
    updated_by: UUID | None


class CategoryListResponse(BaseModel):
    items: list[CategoryResponse]
    pagination: PaginationMeta