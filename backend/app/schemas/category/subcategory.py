from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import SubCategoryStatusEnum

from app.schemas.common.pagination import PaginationMeta


class SubCategoryCreateRequest(BaseModel):
    category_id: UUID
    sub_category_name: str = Field(..., min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=1000)


class SubCategoryUpdateRequest(BaseModel):
    category_id: UUID | None = None
    sub_category_name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=1000)


class SubCategoryStatusUpdateRequest(BaseModel):
    status: SubCategoryStatusEnum


class SubCategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    sub_category_id: UUID
    category_id: UUID

    sub_category_name: str
    description: str | None
    status: SubCategoryStatusEnum

    created_at: datetime
    created_by: UUID | None

    updated_at: datetime | None
    updated_by: UUID | None


class SubCategoryListResponse(BaseModel):
    items: list[SubCategoryResponse]
    pagination: PaginationMeta
