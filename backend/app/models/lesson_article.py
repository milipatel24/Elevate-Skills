from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

if TYPE_CHECKING:
	from app.models.lesson import Lesson


class LessonArticle(BaseModel):
	__tablename__ = "lesson_articles"

	article_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	lesson_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("lessons.lesson_id"),
		nullable=False,
	)

	content: Mapped[str] = mapped_column(Text, nullable=False)

	lesson: Mapped[Lesson] = relationship(back_populates="lesson_articles")
