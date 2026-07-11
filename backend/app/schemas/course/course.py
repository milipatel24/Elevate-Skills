from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import CourseLevelEnum, CourseStatusEnum
from app.schemas.common.pagination import PaginationMeta
from app.schemas.lesson.lesson import LessonResponse


class CourseCreateRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=255)

    description: str | None = Field(default=None, max_length=5000)
    short_description: str | None = Field(default=None, max_length=500)

    category_id: UUID | None = None
    sub_category_id: UUID | None = None

    suggested_category: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    suggested_subcategory: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    # thumbnail_url: str | None = None

    level: CourseLevelEnum | None = None

    language: str | None = Field(
        default=None,
        min_length=2,
        max_length=50,
    )

    price: Decimal | None = Field(
        default=None,
        ge=0,
    )

    discount_percentage: Decimal | None = Field(
        default=None,
        ge=0,
        le=100,
    )


class CourseUpdateRequest(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=3,
        max_length=255,
    )

    description: str | None = Field(default=None, max_length=5000)
    short_description: str | None = Field(default=None, max_length=500)

    category_id: UUID | None = None
    sub_category_id: UUID | None = None

    suggested_category: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    suggested_subcategory: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    # thumbnail_url: str | None = None

    level: CourseLevelEnum | None = None

    language: str | None = Field(
        default=None,
        min_length=2,
        max_length=50,
    )

    price: Decimal | None = Field(
        default=None,
        ge=0,
    )

    discount_percentage: Decimal | None = Field(
        default=None,
        ge=0,
        le=100,
    )


class CourseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    course_id: UUID
    instructor_id: UUID

    category_id: UUID | None
    sub_category_id: UUID | None

    suggested_category: str | None
    suggested_subcategory: str | None

    title: str

    description: str | None
    short_description: str | None

    thumbnail_url: str | None

    level: CourseLevelEnum | None
    language: str | None

    price: Decimal | None
    discount_percentage: Decimal | None

    duration_minutes: int | None

    course_status: CourseStatusEnum

    published_at: datetime | None
    
    rejection_reason: str | None = None
    admin_feedback: str | None = None

    created_at: datetime
    created_by: UUID | None

    updated_at: datetime | None
    updated_by: UUID | None


class CourseListResponse(BaseModel):
    items: list[CourseResponse]
    pagination: PaginationMeta


class ThumbnailUploadResponse(BaseModel):
    """Returned after successful thumbnail upload."""
    thumbnail_url: str


class PublicCurriculumSectionResponse(BaseModel):
    section_id: UUID
    title: str
    description: str | None
    sort_order: int
    lessons: list[LessonResponse]

    model_config = ConfigDict(from_attributes=True)