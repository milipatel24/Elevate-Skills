from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import Boolean, ForeignKey, Numeric
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

if TYPE_CHECKING:
	from app.models.quiz_attempt import QuizAttempt
	from app.models.quiz_question import QuizQuestion


class QuizAnswer(BaseModel):
	__tablename__ = "quiz_answers"

	answer_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	attempt_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("quiz_attempts.attempt_id"),
		nullable=False,
	)

	question_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("quiz_questions.question_id"),
		nullable=False,
	)

	given_answer: Mapped[bool] = mapped_column(Boolean, nullable=False)
	is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
	marks_obtained: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)

	attempt: Mapped[QuizAttempt] = relationship(back_populates="answers")
	question: Mapped[QuizQuestion] = relationship(back_populates="answers")
