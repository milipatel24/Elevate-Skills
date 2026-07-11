from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

if TYPE_CHECKING:
	from app.models.lesson_article import LessonArticle
	from app.models.lesson_progress import LessonProgress
	from app.models.lesson_video import LessonVideo
	from app.models.section import Section


class Lesson(BaseModel):
	__tablename__ = "lessons"

	lesson_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	section_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("sections.section_id"),
		nullable=False,
	)

	title: Mapped[str] = mapped_column(String, nullable=False)
	is_preview: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
	sort_order: Mapped[int] = mapped_column(Integer, nullable=False)

	section: Mapped[Section] = relationship(back_populates="lessons")
	lesson_videos: Mapped[list[LessonVideo]] = relationship(back_populates="lesson")
	lesson_articles: Mapped[list[LessonArticle]] = relationship(back_populates="lesson")
	lesson_progress: Mapped[list[LessonProgress]] = relationship(back_populates="lesson")
