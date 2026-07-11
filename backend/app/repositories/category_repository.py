from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category
from app.models.enums import CategoryStatusEnum
from app.models.course import Course
from app.models.subcategory import SubCategory


class CategoryRepository:

    @staticmethod
    async def get_by_id( db: AsyncSession, category_id: UUID) -> Category | None:
        """
        Fetch a category by its ID, ensuring it is not marked as deleted.    
        """
        stmt = (
            select(Category)
            .where(
                Category.category_id == category_id,
                Category.is_deleted.is_(False),
            )
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_name(db: AsyncSession, category_name: str) -> Category | None:
        """
        Fetch a category by its name, ensuring it is not marked as deleted.
        """
        stmt = (
            select(Category)
            .where(
                func.lower(Category.category_name) == category_name.lower(),
                Category.is_deleted.is_(False),
            )
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()

    @staticmethod
    async def get_deleted_by_name(db: AsyncSession, category_name: str) -> Category | None:
        """
        Fetch a deleted category by its name, allowing for a specific naming pattern for deleted categories.
        """
        deleted_name_prefix = f"{category_name}__deleted__%"

        stmt = (
            select(Category)
            .where(
                or_(
                    func.lower(Category.category_name) == category_name.lower(),
                    Category.category_name.ilike(deleted_name_prefix),
                ),
                Category.is_deleted.is_(True),
            )
            .limit(1)
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()

    @staticmethod
    async def get_all(db: AsyncSession, offset: int, limit: int, status: CategoryStatusEnum | None = None, search: str | None = None) -> list[Category]:
        """
        Fetch a list of categories with optional filtering by status and search term.
        """
        stmt = (
            select(Category)
            .where(Category.is_deleted.is_(False))
        )

        if status is not None:
            stmt = stmt.where(Category.status == status)

        if search:
            stmt = stmt.where(Category.category_name.ilike(f"%{search}%"))

        stmt = (
            stmt
            .order_by(Category.category_name)
            .offset(offset)
            .limit(limit)
        )

        result = await db.execute(stmt)

        return list(result.scalars().all())

    @staticmethod
    async def count_categories(db: AsyncSession, status: CategoryStatusEnum | None = None, search: str | None = None) -> int:
        """
        Count the total number of categories with optional filtering by status and search term.
        """
        stmt = (
            select(func.count(Category.category_id))
            .where(Category.is_deleted.is_(False))
        )

        if status is not None:
            stmt = stmt.where(Category.status == status)

        if search:
            stmt = stmt.where(Category.category_name.ilike(f"%{search}%"))

        result = await db.execute(stmt)

        return result.scalar_one()

    @staticmethod
    async def create(db: AsyncSession, category: Category) -> Category:
        """
        Add a new category to the database and commit the transaction.
        """

        db.add(category)

        await db.commit()

        await db.refresh(category)

        return category

    @staticmethod
    async def update(db: AsyncSession, category: Category) -> Category:
        """
        Update an existing category in the database and commit the transaction.
        """ 

        await db.commit()

        await db.refresh(category)

        return category

    @staticmethod
    async def soft_delete(db: AsyncSession, category: Category) -> Category:
        """ 
        soft delete a category by marking it as deleted and committing the transaction.
        """
        
        await db.commit()

        await db.refresh(category)

        return category

    @staticmethod
    async def has_subcategories( db: AsyncSession, category_id: UUID) -> bool:
        """
        check if a category has any associated subcategories that are not marked as deleted.
        """

        stmt = (
            select(SubCategory.sub_category_id)
            .where(
                SubCategory.category_id == category_id,
                SubCategory.is_deleted.is_(False),
            )
            .limit(1)
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none() is not None

    @staticmethod
    async def has_courses(db: AsyncSession, category_id: UUID) -> bool:
        """
        check if a category has any associated courses that are not marked as deleted.
        """
        stmt = (
            select(Course.course_id)
            .where(
                Course.category_id == category_id,
                Course.is_deleted.is_(False),
            )
            .limit(1)
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none() is not None
