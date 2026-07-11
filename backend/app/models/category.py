from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import Enum, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

from app.models.enums import CategoryStatusEnum

if TYPE_CHECKING:
	from app.models.course import Course
	from app.models.subcategory import SubCategory


class Category(BaseModel):
	__tablename__ = "categories"

	category_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	category_name: Mapped[str] = mapped_column(String, unique=True, nullable=False, index=True)
	description: Mapped[str | None] = mapped_column(Text, nullable=True)
	status: Mapped[CategoryStatusEnum] = mapped_column(Enum(CategoryStatusEnum,
        values_callable=lambda enum_cls: [e.value for e in enum_cls],), nullable=False, default=CategoryStatusEnum.ACTIVE)

	sub_categories: Mapped[list[SubCategory]] = relationship(back_populates="category")
	courses: Mapped[list[Course]] = relationship(back_populates="category")
