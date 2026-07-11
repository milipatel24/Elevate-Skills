from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

from app.models.enums import NotificationTypeEnum

if TYPE_CHECKING:
	from app.models.user import User


class Notification(BaseModel):
	__tablename__ = "notifications"

	notification_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	user_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("users.user_id"),
		nullable=False,
	)

	title: Mapped[str] = mapped_column(String, nullable=False)
	message: Mapped[str] = mapped_column(Text, nullable=False)
	notification_type: Mapped[NotificationTypeEnum] = mapped_column(Enum(NotificationTypeEnum, values_callable=lambda enum_cls: [e.value for e in enum_cls],), nullable=False)
	is_read: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
	read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

	user: Mapped[User] = relationship(back_populates="notifications")
