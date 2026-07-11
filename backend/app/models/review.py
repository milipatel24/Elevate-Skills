from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

from app.models.enums import ReviewStatusEnum


if TYPE_CHECKING:
	from app.models.course import Course
	from app.models.student_profile import StudentProfile


class Review(BaseModel):
	__tablename__ = "course_reviews"
	__table_args__ = (
		UniqueConstraint("student_id", "course_id", name="uq_course_reviews_student_course"),
	)

	review_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	course_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("courses.course_id"),
		nullable=False,
	)

	student_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("student_profiles.student_profile_id"),
		nullable=False,
	)

	rating: Mapped[int] = mapped_column(Integer, nullable=False)
	review_text: Mapped[str | None] = mapped_column(Text, nullable=True)
	review_status: Mapped[ReviewStatusEnum] = mapped_column(Enum(ReviewStatusEnum, values_callable=lambda enum_cls: [e.value for e in enum_cls],), nullable=False,)

	course: Mapped[Course] = relationship(back_populates="reviews")
	student: Mapped[StudentProfile] = relationship(back_populates="reviews")
