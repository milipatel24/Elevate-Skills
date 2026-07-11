from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.quiz_question import QuizQuestion

class QuizQuestionRepository:
    
    @staticmethod
    async def create(db: AsyncSession, question: QuizQuestion) -> QuizQuestion:
        db.add(question)
        await db.commit()
        await db.refresh(question)
        return question

    @staticmethod
    async def get_by_id(db: AsyncSession, question_id: UUID) -> QuizQuestion | None:
        query = select(QuizQuestion).where(
            QuizQuestion.question_id == question_id,
            QuizQuestion.is_deleted.is_(False)
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def update(db: AsyncSession, question: QuizQuestion) -> QuizQuestion:
        db.add(question)
        await db.commit()
        await db.refresh(question)
        return question

    @staticmethod
    async def delete(db: AsyncSession, question: QuizQuestion) -> QuizQuestion:
        question.is_deleted = True
        db.add(question)
        await db.commit()
        await db.refresh(question)
        return question

    @staticmethod
    async def get_all_by_quiz_id(db: AsyncSession, quiz_id: UUID) -> list[QuizQuestion]:
        query = select(QuizQuestion).where(
            QuizQuestion.quiz_id == quiz_id,
            QuizQuestion.is_deleted.is_(False)
        ).order_by(QuizQuestion.sort_order)
        result = await db.execute(query)
        return list(result.scalars().all())
