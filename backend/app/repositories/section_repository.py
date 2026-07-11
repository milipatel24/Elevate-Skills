from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.section import Section


class SectionRepository:

    @staticmethod
    async def create(db: AsyncSession, section: Section) -> Section:
        """Add a new section to the database and return the created section instance."""

        db.add(section)
        await db.commit()
        await db.refresh(section)
        return section


    @staticmethod
    async def get_by_id(db: AsyncSession, section_id: UUID) -> Section | None:
        """Fetch a section by ID, ensuring it is not marked as deleted."""

        stmt = (
            select(Section)
            .where(
                Section.section_id == section_id,
                Section.is_deleted.is_(False),
            )
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()


    @staticmethod
    async def get_by_course(db: AsyncSession, course_id: UUID) -> list[Section]:
        """Fetch all sections for a given course, ordered by sort_order, ensuring they are not marked as deleted."""

        stmt = (
            select(Section)
            .where(
                Section.course_id == course_id,
                Section.is_deleted.is_(False),
            )
            .order_by(Section.sort_order)
        )

        result = await db.execute(stmt)

        return list(result.scalars().all())


    @staticmethod
    async def count_by_course(db: AsyncSession, course_id: UUID) -> int:
        """Count the number of sections for a given course, ensuring they are not marked as deleted."""

        stmt = (
            select(func.count(Section.section_id))
            .where(
                Section.course_id == course_id,
                Section.is_deleted.is_(False),
            )
        )

        result = await db.execute(stmt)

        return result.scalar_one()


    @staticmethod
    async def update(db: AsyncSession, section: Section) -> Section:
        """Update a section in the database and return the updated section instance."""

        db.add(section)
        await db.commit()
        await db.refresh(section)

        return section


    @staticmethod
    async def soft_delete(db: AsyncSession, section: Section) -> Section:
        """Soft delete a section. Sets is_deleted flag instead of removing."""

        db.add(section)
        await db.commit()
        await db.refresh(section)

        return section