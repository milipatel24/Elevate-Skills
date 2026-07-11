from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

if TYPE_CHECKING:
	from app.models.user import User


class AuditLog(BaseModel):
	__tablename__ = "audit_logs"

	audit_log_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	user_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("users.user_id"),
		nullable=False,
	)

	action: Mapped[str] = mapped_column(String, nullable=False)
	table_name: Mapped[str] = mapped_column(String, nullable=False)
	record_id: Mapped[UUIDType | None] = mapped_column(UUID(as_uuid=True), nullable=True)
	old_value: Mapped[str | None] = mapped_column(Text, nullable=True)
	new_value: Mapped[str | None] = mapped_column(Text, nullable=True)
	ip_address: Mapped[str | None] = mapped_column(String, nullable=True)
	user_agent: Mapped[str | None] = mapped_column(Text, nullable=True)

	user: Mapped[User] = relationship(back_populates="audit_logs")
