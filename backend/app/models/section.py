from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

if TYPE_CHECKING:
	from app.models.course import Course
	from app.models.lesson import Lesson


class Section(BaseModel):
	__tablename__ = "sections"

	section_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	course_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("courses.course_id"),
		nullable=False,
	)

	title: Mapped[str] = mapped_column(String, nullable=False)
	description: Mapped[str | None] = mapped_column(Text, nullable=True)
	sort_order: Mapped[int] = mapped_column(Integer, nullable=False)

	course: Mapped[Course] = relationship(back_populates="sections")
	lessons: Mapped[list[Lesson]] = relationship(back_populates="section")
