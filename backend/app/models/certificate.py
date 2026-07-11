from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

if TYPE_CHECKING:
	from app.models.course import Course
	from app.models.enrollment import Enrollment
	from app.models.student_profile import StudentProfile


class Certificate(BaseModel):
	__tablename__ = "certificates"

	certificate_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	enrollment_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("enrollments.enrollment_id"),
		unique=True,
		nullable=False,
	)

	student_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("student_profiles.student_profile_id"),
		nullable=False,
	)

	course_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("courses.course_id"),
		nullable=False,
	)

	certificate_url: Mapped[str | None] = mapped_column(String, nullable=True)
	certificate_code: Mapped[str] = mapped_column(String, unique=True, nullable=False)
	issued_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

	enrollment: Mapped[Enrollment] = relationship(back_populates="certificate")
	student: Mapped[StudentProfile] = relationship(back_populates="certificates")
	course: Mapped[Course] = relationship(back_populates="certificates")
