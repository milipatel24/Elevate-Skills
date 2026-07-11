from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import Enum, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

from app.models.enums import RoleNameEnum

if TYPE_CHECKING:
	from app.models.user import User


class Role(BaseModel):
    __tablename__ = "roles"

    role_id: Mapped[UUIDType] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    role_name: Mapped[RoleNameEnum] = mapped_column(Enum(RoleNameEnum, values_callable=lambda enum_cls: [e.value for e in enum_cls],), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String, nullable=False)

    users: Mapped[list[User]] = relationship(back_populates="role")
