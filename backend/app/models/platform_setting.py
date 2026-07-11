from __future__ import annotations

from uuid import UUID as UUIDType, uuid4

from sqlalchemy import String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base_model import BaseModel


class PlatformSetting(BaseModel):
	__tablename__ = "platform_settings"

	setting_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	setting_key: Mapped[str] = mapped_column(String, unique=True, nullable=False)
	setting_value: Mapped[str] = mapped_column(String, nullable=False)
	description: Mapped[str | None] = mapped_column(Text, nullable=True)
