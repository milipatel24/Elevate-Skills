from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.quiz import Quiz


class QuizRepository:

    @staticmethod
    async def create(db: AsyncSession, quiz: Quiz) -> Quiz:
        db.add(quiz)
        await db.commit()
        await db.refresh(quiz)
        return quiz

    @staticmethod
    async def get_by_course_id(db: AsyncSession, course_id: UUID) -> Quiz | None:
        """Fetch a quiz by course_id, eagerly loading its questions."""
        query = (
            select(Quiz)
            .where(
                Quiz.course_id == course_id,
                Quiz.is_deleted.is_(False)
            )
            .options(selectinload(Quiz.questions))
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def update(db: AsyncSession, quiz: Quiz) -> Quiz:
        db.add(quiz)
        await db.commit()
        await db.refresh(quiz)
        return quiz

    @staticmethod
    async def delete(db: AsyncSession, quiz: Quiz) -> Quiz:
        quiz.is_deleted = True
        db.add(quiz)
        await db.commit()
        await db.refresh(quiz)
        return quiz
