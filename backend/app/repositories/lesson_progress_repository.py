from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.lesson_progress import LessonProgress


class LessonProgressRepository:

    @staticmethod
    async def get_by_enrollment_and_lesson(db: AsyncSession, enrollment_id: UUID, lesson_id: UUID) -> LessonProgress | None:
        """Fetch a specific lesson progress record for an enrollment.

        NOTE: there is currently no DB-level unique constraint on
        (enrollment_id, lesson_id), so in rare cases (race conditions, retries)
        more than one active row could exist. This method defensively returns
        the most recently updated/created row rather than crashing.
        """
        query = (
            select(LessonProgress)
            .where(
                LessonProgress.enrollment_id == enrollment_id,
                LessonProgress.lesson_id == lesson_id,
                LessonProgress.is_deleted.is_(False)
            )
            .order_by(LessonProgress.updated_at.desc().nullslast(), LessonProgress.created_at.desc())
        )
        result = await db.execute(query)
        return result.scalars().first()

    @staticmethod
    async def create(db: AsyncSession, progress: LessonProgress) -> LessonProgress:
        """Create a new lesson progress record."""
        db.add(progress)
        await db.commit()
        await db.refresh(progress)
        return progress

    @staticmethod
    async def update(db: AsyncSession, progress: LessonProgress) -> LessonProgress:
        """Update an existing lesson progress record."""
        db.add(progress)
        await db.commit()
        await db.refresh(progress)
        return progress
