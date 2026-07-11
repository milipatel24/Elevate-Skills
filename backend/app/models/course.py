from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

from app.models.enums import (
    CourseLevelEnum,
    CourseStatusEnum,
)

if TYPE_CHECKING:
	from app.models.category import Category
	from app.models.certificate import Certificate
	from app.models.chat_session import ChatSession
	from app.models.course_document import CourseDocument
	from app.models.enrollment import Enrollment
	from app.models.instructor_profile import InstructorProfile
	from app.models.payment import Payment
	from app.models.review import Review
	from app.models.section import Section
	from app.models.subcategory import SubCategory
	from app.models.quiz import Quiz


class Course(BaseModel):
	__tablename__ = "courses"

	course_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	instructor_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("instructor_profiles.instructor_profile_id"),
		nullable=False,
	)

	category_id: Mapped[UUIDType | None] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("categories.category_id"),
		nullable=True
	)

	sub_category_id: Mapped[UUIDType | None] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("sub_categories.sub_category_id"),
		nullable=True,    
	)

	suggested_category: Mapped[str | None] = mapped_column(
        String,
        nullable=True,
        comment="Instructor suggested category when category is not available",
    )

	suggested_subcategory: Mapped[str | None] = mapped_column(
        String,
        nullable=True,
        comment="Instructor suggested sub-category when sub-category is not available",
    )


	title: Mapped[str] = mapped_column(String, nullable=False, index=True)
	description: Mapped[str | None] = mapped_column(Text, nullable=True)
	short_description: Mapped[str | None] = mapped_column(Text, nullable=True)
	thumbnail_url: Mapped[str | None] = mapped_column(String, nullable=True)
	level: Mapped[CourseLevelEnum | None] = mapped_column(Enum(CourseLevelEnum, values_callable=lambda enum_cls: [e.value for e in enum_cls],), nullable=True)
	language: Mapped[str | None] = mapped_column(String, nullable=True)
	price: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
	discount_percentage: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
	discount_start_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
	discount_end_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
	duration_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
	course_status: Mapped[CourseStatusEnum] = mapped_column(Enum(CourseStatusEnum, values_callable=lambda enum_cls: [e.value for e in enum_cls],), nullable=False, default=CourseStatusEnum.DRAFT)
	published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
	approved_by: Mapped[UUIDType | None] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("users.user_id"),
		nullable=True,
	)
	approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
	rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
	admin_feedback: Mapped[str | None] = mapped_column(Text, nullable=True)

	instructor: Mapped[InstructorProfile] = relationship(back_populates="courses")
	category: Mapped[Category | None] = relationship(back_populates="courses")
	sub_category: Mapped[SubCategory | None] = relationship(back_populates="courses")
	sections: Mapped[list[Section]] = relationship(back_populates="course")
	enrollments: Mapped[list[Enrollment]] = relationship(back_populates="course")
	payments: Mapped[list[Payment]] = relationship(back_populates="course")
	reviews: Mapped[list[Review]] = relationship(back_populates="course")
	certificates: Mapped[list[Certificate]] = relationship(back_populates="course")
	chat_sessions: Mapped[list[ChatSession]] = relationship(back_populates="course")
	documents: Mapped[list[CourseDocument]] = relationship(back_populates="course")
	quiz: Mapped[Quiz] = relationship(back_populates="course", uselist=False)
