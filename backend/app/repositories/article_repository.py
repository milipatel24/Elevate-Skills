from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.lesson_article import LessonArticle


class ArticleRepository:

    @staticmethod
    async def create(db: AsyncSession, article: LessonArticle) -> LessonArticle:
        """Add a new lesson article to the database and return the created instance."""

        db.add(article)
        await db.commit()
        await db.refresh(article)
        return article


    @staticmethod
    async def get_by_lesson_id(db: AsyncSession, lesson_id: UUID) -> LessonArticle | None:
        """Fetch an article by lesson ID, ensuring it is not marked as deleted."""

        stmt = (
            select(LessonArticle)
            .where(
                LessonArticle.lesson_id == lesson_id,
                LessonArticle.is_deleted.is_(False),
            )
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()


    @staticmethod
    async def update(db: AsyncSession, article: LessonArticle) -> LessonArticle:
        """Update a lesson article in the database and return the updated instance."""

        db.add(article)
        await db.commit()
        await db.refresh(article)

        return article

    @staticmethod
    async def soft_delete(db: AsyncSession, article: LessonArticle) -> LessonArticle:
        """Soft delete a lesson article."""

        db.add(article)
        await db.commit()
        await db.refresh(article)

        return article
