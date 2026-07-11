from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

from app.models.enums import DocumentProcessingStatusEnum

if TYPE_CHECKING:
	from app.models.course import Course
	from app.models.user import User


class CourseDocument(BaseModel):
	__tablename__ = "course_documents"

	document_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	course_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("courses.course_id"),
		nullable=False,
	)

	uploaded_by: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("users.user_id"),
		nullable=False,
	)

	file_name: Mapped[str] = mapped_column(String, nullable=False)
	file_url: Mapped[str] = mapped_column(String, nullable=False)
	file_size_kb: Mapped[int | None] = mapped_column(Integer, nullable=True)
	processing_status: Mapped[DocumentProcessingStatusEnum] = mapped_column(Enum(DocumentProcessingStatusEnum,values_callable=lambda enum_cls: [e.value for e in enum_cls],), nullable=False)
	processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

	course: Mapped[Course] = relationship(back_populates="documents")
	uploader: Mapped[User] = relationship(back_populates="uploaded_documents")
