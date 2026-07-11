from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import Enum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

from app.models.enums import QuizStatusEnum

if TYPE_CHECKING:
	from app.models.course import Course
	from app.models.quiz_attempt import QuizAttempt
	from app.models.quiz_question import QuizQuestion


class Quiz(BaseModel):
	__tablename__ = "quizzes"

	quiz_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	course_id: Mapped[UUIDType] = mapped_column(
	    UUID(as_uuid=True),
	    ForeignKey("courses.course_id"),
	    unique=True,
	    index=True,
	    nullable=False,
	)

	title: Mapped[str] = mapped_column(String, nullable=False)
	description: Mapped[str | None] = mapped_column(Text, nullable=True)
	total_marks: Mapped[int] = mapped_column(Integer, nullable=False)
	passing_marks: Mapped[int] = mapped_column(Integer, nullable=False)
	time_limit_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
	status: Mapped[QuizStatusEnum] = mapped_column(Enum(QuizStatusEnum, values_callable=lambda enum_cls: [e.value for e in enum_cls],), nullable=False)

	course: Mapped[Course] = relationship(back_populates="quiz")
	questions: Mapped[list[QuizQuestion]] = relationship(back_populates="quiz")
	attempts: Mapped[list[QuizAttempt]] = relationship(back_populates="quiz")
