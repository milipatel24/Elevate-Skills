from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID as UUIDType, uuid4

from sqlalchemy import Enum, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

from app.models.enums import SubCategoryStatusEnum

if TYPE_CHECKING:
	from app.models.category import Category
	from app.models.course import Course


class SubCategory(BaseModel):
	__tablename__ = "sub_categories"  
	__table_args__ = (
        UniqueConstraint(
            "category_id",
            "sub_category_name",
            name="uq_subcategory_name_per_category",
        ),
    )

	sub_category_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		primary_key=True,
		default=uuid4,
	)

	category_id: Mapped[UUIDType] = mapped_column(
		UUID(as_uuid=True),
		ForeignKey("categories.category_id"),
		nullable=False,
	)

	sub_category_name: Mapped[str] = mapped_column(String, nullable=False, index=True)
	description: Mapped[str | None] = mapped_column(Text, nullable=True)
	status: Mapped[SubCategoryStatusEnum] = mapped_column(Enum(SubCategoryStatusEnum, values_callable=lambda enum_cls: [e.value for e in enum_cls],), nullable=False, default=SubCategoryStatusEnum.ACTIVE)

	category: Mapped[Category] = relationship(back_populates="sub_categories")
	courses: Mapped[list[Course]] = relationship(back_populates="sub_category")
