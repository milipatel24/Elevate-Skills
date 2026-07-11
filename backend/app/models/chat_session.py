from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

if TYPE_CHECKING:
	from app.models.chat_message import ChatMessage
	from app.models.course import Course
	from app.models.user import User


class ChatSession(BaseModel):
	__tablename__ = "ai_chat_sessions"

	session_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	user_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("users.user_id"),
		nullable=False,
	)

	course_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("courses.course_id"),
		nullable=False,
	)

	title: Mapped[str | None] = mapped_column(String, nullable=True)

	user: Mapped[User] = relationship(back_populates="chat_sessions")
	course: Mapped[Course] = relationship(back_populates="chat_sessions")
	messages: Mapped[list[ChatMessage]] = relationship(back_populates="session")
