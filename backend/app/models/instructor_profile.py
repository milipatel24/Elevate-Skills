from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

if TYPE_CHECKING:
	from app.models.course import Course
	from app.models.user import User


class InstructorProfile(BaseModel):
	__tablename__ = "instructor_profiles"

	instructor_profile_id: Mapped[UUIDType] = mapped_column(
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

	qualification: Mapped[str | None] = mapped_column(String, nullable=True)
	expertise: Mapped[str | None] = mapped_column(String, nullable=True)
	experience_years: Mapped[int | None] = mapped_column(Integer, nullable=True)
	bio: Mapped[str | None] = mapped_column(Text, nullable=True)
	linkedin_url: Mapped[str | None] = mapped_column(String, nullable=True)

	user: Mapped[User] = relationship(back_populates="instructor_profile")
	courses: Mapped[list[Course]] = relationship(back_populates="instructor")
