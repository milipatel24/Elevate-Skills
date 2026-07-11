from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.lesson_video import LessonVideo


class VideoRepository:

    @staticmethod
    async def create(db: AsyncSession, video: LessonVideo) -> LessonVideo:
        """Add a new lesson video to the database and return the created instance."""

        db.add(video)
        await db.commit()
        await db.refresh(video)
        return video


    @staticmethod
    async def get_by_lesson_id(db: AsyncSession, lesson_id: UUID) -> LessonVideo | None:
        """Fetch a video by lesson ID, ensuring it is not marked as deleted."""

        stmt = (
            select(LessonVideo)
            .where(
                LessonVideo.lesson_id == lesson_id,
                LessonVideo.is_deleted.is_(False),
            )
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()


    @staticmethod
    async def update(db: AsyncSession, video: LessonVideo) -> LessonVideo:
        """Update a lesson video in the database and return the updated instance."""

        db.add(video)
        await db.commit()
        await db.refresh(video)

        return video


    @staticmethod
    async def soft_delete(db: AsyncSession, video: LessonVideo) -> LessonVideo:
        """Soft delete a lesson video."""

        db.add(video)
        await db.commit()
        await db.refresh(video)

        return video
