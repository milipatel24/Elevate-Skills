from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID as UUIDType

from sqlalchemy import Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class BaseModel(Base):
    __abstract__ = True

    is_deleted: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    created_by: Mapped[UUIDType | None] = mapped_column(
        UUID(as_uuid=True),
        nullable=True
    )

    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        onupdate=lambda: datetime.now(timezone.utc)
    )

    updated_by: Mapped[UUIDType | None] = mapped_column(
        UUID(as_uuid=True),
        nullable=True
    )

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    deleted_by: Mapped[UUIDType | None] = mapped_column(
        UUID(as_uuid=True),
        nullable=True
    )
