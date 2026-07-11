from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

from app.models.enums import PaymentStatusEnum

if TYPE_CHECKING:
	from app.models.course import Course
	from app.models.enrollment import Enrollment
	from app.models.student_profile import StudentProfile


class Payment(BaseModel):
	__tablename__ = "payments"

	payment_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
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

	enrollment_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("enrollments.enrollment_id"),
		nullable=False,
	)

	amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
	currency: Mapped[str] = mapped_column(String, nullable=False, default="INR")
	payment_method: Mapped[str | None] = mapped_column(String, nullable=True)
	transaction_id: Mapped[str] = mapped_column(String, unique=True, nullable=False)
	payment_status: Mapped[PaymentStatusEnum] = mapped_column(Enum(PaymentStatusEnum, values_callable=lambda enum_cls: [e.value for e in enum_cls],), nullable=False)
	instructor_amount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
	platform_amount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
	revenue_pct: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True,)
	paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

	student: Mapped[StudentProfile] = relationship(back_populates="payments")
	course: Mapped[Course] = relationship(back_populates="payments")
	enrollment: Mapped[Enrollment] = relationship(back_populates="payments")
