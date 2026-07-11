from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

if TYPE_CHECKING:
	from app.models.certificate import Certificate
	from app.models.enrollment import Enrollment
	from app.models.payment import Payment
	from app.models.review import Review
	from app.models.user import User
	from app.models.quiz_attempt import QuizAttempt


class StudentProfile(BaseModel):
	__tablename__ = "student_profiles"

	student_profile_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	user_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("users.user_id"),
		unique=True,
		nullable=False,
	)

	education_level: Mapped[str | None] = mapped_column(String, nullable=True)
	learning_goal: Mapped[str | None] = mapped_column(Text, nullable=True)
	preferred_language: Mapped[str | None] = mapped_column(String, nullable=True)
	bio: Mapped[str | None] = mapped_column(Text, nullable=True)

	user: Mapped[User] = relationship(back_populates="student_profile")
	enrollments: Mapped[list[Enrollment]] = relationship(back_populates="student")
	payments: Mapped[list[Payment]] = relationship(back_populates="student")
	reviews: Mapped[list[Review]] = relationship(back_populates="student")
	certificates: Mapped[list[Certificate]] = relationship(back_populates="student")
	quiz_attempts: Mapped[list[QuizAttempt]] = relationship(back_populates="student")