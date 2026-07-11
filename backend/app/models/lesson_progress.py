from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

from sqlalchemy import Enum
from app.models.enums import LessonProgressStatusEnum


if TYPE_CHECKING:
	from app.models.enrollment import Enrollment
	from app.models.lesson import Lesson


class LessonProgress(BaseModel):
	__tablename__ = "lesson_progress"

	lesson_progress_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	enrollment_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("enrollments.enrollment_id"),
		nullable=False,
	)

	lesson_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("lessons.lesson_id"),
		nullable=False,
	)

	status: Mapped[LessonProgressStatusEnum] = mapped_column(Enum(LessonProgressStatusEnum, values_callable=lambda enum_cls: [e.value for e in enum_cls],),nullable=False,)
	completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

	enrollment: Mapped[Enrollment] = relationship(back_populates="lesson_progress")
	lesson: Mapped[Lesson] = relationship(back_populates="lesson_progress")
