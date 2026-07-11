from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import Date, Enum, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

from app.models.enums import (
    AccountStatusEnum,
    GenderEnum,
)

if TYPE_CHECKING:
	from app.models.audit_log import AuditLog
	from app.models.chat_session import ChatSession
	from app.models.course_document import CourseDocument
	from app.models.instructor_profile import InstructorProfile
	from app.models.notification import Notification
	from app.models.role import Role
	from app.models.student_profile import StudentProfile
	from app.models.password_reset_token import PasswordResetToken
	from app.models.refresh_token import RefreshToken

class User(BaseModel):
	__tablename__ = "users"

	user_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	role_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("roles.role_id"),
		nullable=False,
	)

	full_name: Mapped[str] = mapped_column(String, nullable=False)
	email: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
	password: Mapped[str] = mapped_column(String, nullable=False)
	phone: Mapped[str | None] = mapped_column(String, nullable=True)
	profile_image: Mapped[str | None] = mapped_column(String, nullable=True)
	gender: Mapped[GenderEnum | None] = mapped_column(Enum(GenderEnum, values_callable=lambda enum_cls: [e.value for e in enum_cls],), nullable=True)
	date_of_birth: Mapped[date | None] = mapped_column(Date, nullable=True)
	account_status: Mapped[AccountStatusEnum] = mapped_column(
    	Enum(AccountStatusEnum, values_callable=lambda enum_cls: [e.value for e in enum_cls],),
    	nullable=False
	)
	role: Mapped[Role] = relationship(back_populates="users")
	student_profile: Mapped[StudentProfile | None] = relationship(
		back_populates="user",
		uselist=False,
	)
	instructor_profile: Mapped[InstructorProfile | None] = relationship(
		back_populates="user",
		uselist=False,
	)
	chat_sessions: Mapped[list[ChatSession]] = relationship(back_populates="user")
	uploaded_documents: Mapped[list[CourseDocument]] = relationship(back_populates="uploader")
	notifications: Mapped[list[Notification]] = relationship(back_populates="user")
	audit_logs: Mapped[list[AuditLog]] = relationship(back_populates="user")
	refresh_tokens: Mapped[list["RefreshToken"]] = relationship( "RefreshToken", back_populates="user", cascade="all, delete-orphan",)
	password_reset_tokens: Mapped[list["PasswordResetToken"]] = relationship( "PasswordResetToken", back_populates="user", cascade="all, delete-orphan",)
