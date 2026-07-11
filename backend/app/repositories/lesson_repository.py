from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.lesson import Lesson


class LessonRepository:

    @staticmethod
    async def create(db: AsyncSession, lesson: Lesson) -> Lesson:
        """Add a new lesson to the database and return the created lesson instance."""

        db.add(lesson)
        await db.commit()
        await db.refresh(lesson)
        
        # Load relationships so response model can compute content_type
        stmt = (
            select(Lesson)
            .where(Lesson.lesson_id == lesson.lesson_id)
            .options(
                selectinload(Lesson.lesson_videos),
                selectinload(Lesson.lesson_articles)
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one()

    @staticmethod
    async def get_by_id(db: AsyncSession, lesson_id: UUID) -> Lesson | None:
        """Fetch a lesson by ID, ensuring it is not marked as deleted."""

        stmt = (
            select(Lesson)
            .where(
                Lesson.lesson_id == lesson_id,
                Lesson.is_deleted.is_(False),
            )
            .options(
                selectinload(Lesson.lesson_videos),
                selectinload(Lesson.lesson_articles)
            )
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_id_for_update(db: AsyncSession, lesson_id: UUID) -> Lesson | None:
        """Fetch a lesson by ID with a row lock to prevent race conditions."""

        stmt = (
            select(Lesson)
            .where(
                Lesson.lesson_id == lesson_id,
                Lesson.is_deleted.is_(False),
            )
            .with_for_update()
            .options(
                selectinload(Lesson.lesson_videos),
                selectinload(Lesson.lesson_articles)
            )
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_section(db: AsyncSession, section_id: UUID) -> list[Lesson]:
        """Fetch all lessons for a given section, ensuring they are not marked as deleted."""

        stmt = (
            select(Lesson)
            .where(
                Lesson.section_id == section_id,
                Lesson.is_deleted.is_(False),
            )
            .options(
                selectinload(Lesson.lesson_videos),
                selectinload(Lesson.lesson_articles)
            )
        )

        result = await db.execute(stmt)

        return list(result.scalars().all())

    @staticmethod
    async def get_by_section_ordered(db: AsyncSession, section_id: UUID) -> list[Lesson]:
        """Fetch all lessons for a given section, ordered by sort_order, ensuring they are not marked as deleted."""

        stmt = (
            select(Lesson)
            .where(
                Lesson.section_id == section_id,
                Lesson.is_deleted.is_(False),
            )
            .order_by(Lesson.sort_order)
            .options(
                selectinload(Lesson.lesson_videos),
                selectinload(Lesson.lesson_articles)
            )
        )

        result = await db.execute(stmt)

        return list(result.scalars().all())

    @staticmethod
    async def count_by_section(db: AsyncSession, section_id: UUID) -> int:
        """Count the number of lessons for a given section, ensuring they are not marked as deleted."""

        stmt = (
            select(func.count(Lesson.lesson_id))
            .where(
                Lesson.section_id == section_id,
                Lesson.is_deleted.is_(False),
            )
        )

        result = await db.execute(stmt)

        return result.scalar_one()

    @staticmethod
    async def update(db: AsyncSession, lesson: Lesson) -> Lesson:
        """Update a lesson in the database and return the updated lesson instance."""

        db.add(lesson)
        await db.commit()
        await db.refresh(lesson)

        # Load relationships so response model can compute content_type
        stmt = (
            select(Lesson)
            .where(Lesson.lesson_id == lesson.lesson_id)
            .options(
                selectinload(Lesson.lesson_videos),
                selectinload(Lesson.lesson_articles)
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one()

    @staticmethod
    async def soft_delete(db: AsyncSession, lesson: Lesson) -> Lesson:
        """Soft delete a lesson. Sets is_deleted flag instead of removing."""

        db.add(lesson)
        await db.commit()
        await db.refresh(lesson)

        # Load relationships so response model can compute content_type
        stmt = (
            select(Lesson)
            .where(Lesson.lesson_id == lesson.lesson_id)
            .options(
                selectinload(Lesson.lesson_videos),
                selectinload(Lesson.lesson_articles)
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one()

    @staticmethod
    async def reorder(db: AsyncSession, section_id: UUID, lesson_orders: dict[UUID, int]) -> None:
        """Reorder multiple lessons within a section in a single atomic transaction."""
        
        # We need to update multiple rows.
        for lesson_id, sort_order in lesson_orders.items():
            stmt = (
                update(Lesson)
                .where(
                    Lesson.lesson_id == lesson_id,
                    Lesson.section_id == section_id,
                    Lesson.is_deleted.is_(False)
                )
                .values(sort_order=sort_order)
            )
            await db.execute(stmt)
            
        await db.commit()
