from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

from app.models.enums import QuizResultStatusEnum

if TYPE_CHECKING:
	from app.models.enrollment import Enrollment
	from app.models.quiz import Quiz
	from app.models.quiz_answer import QuizAnswer
	from app.models.student_profile import StudentProfile


class QuizAttempt(BaseModel):
	__tablename__ = "quiz_attempts"

	attempt_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	quiz_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("quizzes.quiz_id"),
		nullable=False,
		index=True
	)

	student_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("student_profiles.student_profile_id"),
		nullable=False,
		index=True
	)

	enrollment_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("enrollments.enrollment_id"),
		nullable=False,
		index=True
	)

	started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
	submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
	score: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True,)
	result_status: Mapped[QuizResultStatusEnum | None] = mapped_column(Enum(QuizResultStatusEnum, values_callable=lambda enum_cls: [e.value for e in enum_cls],), nullable=True)

	quiz: Mapped[Quiz] = relationship(back_populates="attempts")
	student: Mapped[StudentProfile] = relationship(back_populates="quiz_attempts")
	enrollment: Mapped[Enrollment] = relationship(back_populates="quiz_attempts")
	answers: Mapped[list[QuizAnswer]] = relationship(back_populates="attempt")
