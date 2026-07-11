from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.course import Course
from app.models.enums import SubCategoryStatusEnum
from app.models.subcategory import SubCategory


class SubCategoryRepository:

    @staticmethod
    async def get_by_id(db: AsyncSession, sub_category_id: UUID) -> SubCategory | None:
        """
        Fetch a subcategory by its ID, ensuring it is not marked as deleted.
        """

        stmt = (
            select(SubCategory)
            .where(
                SubCategory.sub_category_id == sub_category_id,
                SubCategory.is_deleted.is_(False),
            )
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_name(db: AsyncSession, category_id: UUID, sub_category_name: str) -> SubCategory | None:
        """
        Fetch a subcategory by its name within a specific category, ensuring it is not marked as deleted.
        """

        stmt = (
            select(SubCategory)
            .where(
                SubCategory.category_id == category_id,
                func.lower(SubCategory.sub_category_name) == sub_category_name.lower(),
                SubCategory.is_deleted.is_(False),
            )
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()

    @staticmethod
    async def get_deleted_by_name(db: AsyncSession, category_id: UUID, sub_category_name: str) -> SubCategory | None:
        """
        Fetch a deleted subcategory by its name within a specific category.
        """
        
        deleted_name_prefix = f"{sub_category_name}__deleted__%"

        stmt = (
            select(SubCategory)
            .where(
                SubCategory.category_id == category_id,
                or_(
                    func.lower(SubCategory.sub_category_name) == sub_category_name.lower(),
                    SubCategory.sub_category_name.ilike(deleted_name_prefix),
                ),
                SubCategory.is_deleted.is_(True),
            )
            .limit(1)
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()

    @staticmethod
    async def get_all(db: AsyncSession, offset: int, limit: int, status: SubCategoryStatusEnum | None = None, search: str | None = None, category_id: UUID | None = None) -> list[SubCategory]:
        """
        Fetch a list of subcategories with optional filtering by status, search term, and category ID.
        """

        stmt = (
            select(SubCategory)
            .where(SubCategory.is_deleted.is_(False))
        )

        if status is not None:
            stmt = stmt.where(SubCategory.status == status)

        if search:
            stmt = stmt.where(SubCategory.sub_category_name.ilike(f"%{search}%"))

        if category_id is not None:
            stmt = stmt.where(SubCategory.category_id == category_id)

        stmt = (
            stmt
            .order_by(SubCategory.sub_category_name)
            .offset(offset)
            .limit(limit)
        )

        result = await db.execute(stmt)

        return list(result.scalars().all())

    @staticmethod
    async def count_subcategories(db: AsyncSession, status: SubCategoryStatusEnum | None = None, search: str | None = None, category_id: UUID | None = None) -> int:
        """
        Count the total number of subcategories with optional filtering by status, search term, and category ID.
        """

        stmt = (
            select(func.count(SubCategory.sub_category_id))
            .where(SubCategory.is_deleted.is_(False))
        )

        if status is not None:
            stmt = stmt.where(SubCategory.status == status)

        if search:
            stmt = stmt.where(SubCategory.sub_category_name.ilike(f"%{search}%"))

        if category_id is not None:
            stmt = stmt.where(SubCategory.category_id == category_id)

        result = await db.execute(stmt)

        return result.scalar_one()

    @staticmethod
    async def create(db: AsyncSession, sub_category: SubCategory) -> SubCategory:
        """
        Create a new subcategory.
        """

        db.add(sub_category)

        await db.commit()

        await db.refresh(sub_category)

        return sub_category

    @staticmethod
    async def update(db: AsyncSession, sub_category: SubCategory) -> SubCategory:
        """
        Update an existing subcategory.
        """
        
        await db.commit()

        await db.refresh(sub_category)

        return sub_category

    @staticmethod
    async def soft_delete( db: AsyncSession, sub_category: SubCategory) -> SubCategory:
        """
        Soft delete a subcategory.
        """
        
        await db.commit()

        await db.refresh(sub_category)

        return sub_category

    @staticmethod
    async def has_courses( db: AsyncSession, sub_category_id: UUID) -> bool:
        """
        Check if a subcategory has any associated courses.
        """
        
        stmt = (
            select(Course.course_id)
            .where(
                Course.sub_category_id == sub_category_id,
                Course.is_deleted.is_(False),
            )
            .limit(1)
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none() is not None
