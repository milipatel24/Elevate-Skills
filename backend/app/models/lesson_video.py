from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

if TYPE_CHECKING:
	from app.models.lesson import Lesson


class LessonVideo(BaseModel):
	__tablename__ = "lesson_videos"

	video_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	lesson_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("lessons.lesson_id"),
		nullable=False,
	)

	video_source: Mapped[str | None] = mapped_column(String, nullable=True)
	video_url: Mapped[str] = mapped_column(String, nullable=False)
	sort_order: Mapped[int] = mapped_column(Integer, nullable=False)
	file_size_mb: Mapped[int | None] = mapped_column(Integer, nullable=True)
	thumbnail_url: Mapped[str | None] = mapped_column(String, nullable=True)
	duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
	processing_status: Mapped[str] = mapped_column(String, nullable=False)

	lesson: Mapped[Lesson] = relationship(back_populates="lesson_videos")
