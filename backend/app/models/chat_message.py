from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

if TYPE_CHECKING:
	from app.models.chat_session import ChatSession


class ChatMessage(BaseModel):
	__tablename__ = "ai_chat_messages"

	message_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	session_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("ai_chat_sessions.session_id"),
		nullable=False,
	)

	sender_type: Mapped[str] = mapped_column(String, nullable=False)
	message_text: Mapped[str] = mapped_column(Text, nullable=False)

	session: Mapped[ChatSession] = relationship(back_populates="messages")
