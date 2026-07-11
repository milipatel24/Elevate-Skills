from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import Boolean, ForeignKey, Integer, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

if TYPE_CHECKING:
	from app.models.quiz import Quiz
	from app.models.quiz_answer import QuizAnswer


class QuizQuestion(BaseModel):
	__tablename__ = "quiz_questions"

	question_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	quiz_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("quizzes.quiz_id"),
		nullable=False,
	)

	question_text: Mapped[str] = mapped_column(Text, nullable=False)
	correct_answer: Mapped[bool] = mapped_column(Boolean, nullable=False)
	marks: Mapped[int] = mapped_column(Integer, nullable=False)
	sort_order: Mapped[int] = mapped_column(Integer, nullable=False)

	quiz: Mapped[Quiz] = relationship(back_populates="questions")
	answers: Mapped[list[QuizAnswer]] = relationship(back_populates="question")
