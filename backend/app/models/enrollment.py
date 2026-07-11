from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.enums import EnrollmentStatusEnum

from app.models.base_model import BaseModel

if TYPE_CHECKING:
	from app.models.certificate import Certificate
	from app.models.course import Course
	from app.models.lesson_progress import LessonProgress
	from app.models.payment import Payment
	from app.models.quiz_attempt import QuizAttempt
	from app.models.student_profile import StudentProfile


class Enrollment(BaseModel):
	__tablename__ = "enrollments"
	__table_args__ = (
		UniqueConstraint("student_id", "course_id", name="uq_enrollments_student_course"),
	)

	enrollment_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	student_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("student_profiles.student_profile_id"),
		nullable=False,
	)

	course_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("courses.course_id"),
		nullable=False,
	)

	enrollment_status: Mapped[EnrollmentStatusEnum] = mapped_column(Enum(EnrollmentStatusEnum, values_callable=lambda enum_cls: [e.value for e in enum_cls],),nullable=False,)
	progress_percentage: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
	completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

	student: Mapped[StudentProfile] = relationship(back_populates="enrollments")
	course: Mapped[Course] = relationship(back_populates="enrollments")
	lesson_progress: Mapped[list[LessonProgress]] = relationship(back_populates="enrollment")
	quiz_attempts: Mapped[list[QuizAttempt]] = relationship(back_populates="enrollment")
	payments: Mapped[list[Payment]] = relationship(back_populates="enrollment")
	certificate: Mapped[Certificate | None] = relationship(back_populates="enrollment", uselist=False)
