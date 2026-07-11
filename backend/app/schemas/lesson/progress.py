from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict
from app.models.enums import LessonProgressStatusEnum


class LessonProgressItemResponse(BaseModel):
    lesson_id: UUID
    title: str
    is_preview: bool
    sort_order: int
    content_type: str | None = None
    status: LessonProgressStatusEnum
    completed_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class OverallProgressResponse(BaseModel):
    total_lessons: int
    completed_lessons: int
    progress_percentage: float
    lessons: list[LessonProgressItemResponse]


class ProgressUpdateResponse(BaseModel):
    message: str
    status: LessonProgressStatusEnum


class CourseInEnrollmentResponse(BaseModel):
    course_id: UUID
    title: str
    thumbnail_url: str | None = None
    level: str | None = None
    language: str | None = None
    duration_minutes: int | None = None
    category: str | None = None
    instructor_name: str | None = None


class EnrollmentListItemResponse(BaseModel):
    enrollment_id: UUID
    enrollment_status: str
    progress_percentage: float
    completed_at: datetime | None = None
    enrolled_at: datetime | None = None
    course: CourseInEnrollmentResponse


class LessonInEnrollmentDetailResponse(BaseModel):
    lesson_id: UUID
    title: str
    sort_order: int
    is_preview: bool
    is_completed: bool


class SectionInEnrollmentDetailResponse(BaseModel):
    section_id: UUID
    title: str
    sort_order: int
    lessons: list[LessonInEnrollmentDetailResponse]


class CourseInEnrollmentDetailResponse(CourseInEnrollmentResponse):
    sections: list[SectionInEnrollmentDetailResponse]


class EnrollmentDetailResponse(BaseModel):
    enrollment_id: UUID
    enrollment_status: str
    progress_percentage: float
    completed_at: datetime | None = None
    enrolled_at: datetime | None = None
    course: CourseInEnrollmentDetailResponse


class EnrollmentStatusResponse(BaseModel):
    course_id: UUID
    is_enrolled: bool
    enrollment_id: UUID | None = None
    enrollment_status: str | None = None


class PaymentRequiredResponse(BaseModel):
    enrolled: bool = False
    payment_required: bool = True
    message: str
    course_id: UUID
    price: float


class EnrollSuccessResponse(BaseModel):
    enrollment_id: UUID
    course_id: UUID
    enrollment_status: str
    message: str
