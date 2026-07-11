from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.quiz_attempt import QuizAttempt
from app.models.quiz_answer import QuizAnswer
from app.models.enums import QuizResultStatusEnum
from app.models.quiz import Quiz


class QuizAttemptRepository:

    @staticmethod
    async def create(db: AsyncSession, attempt: QuizAttempt) -> QuizAttempt:
        """Create a new quiz attempt."""
        db.add(attempt)
        await db.commit()
        await db.refresh(attempt)
        return attempt

    @staticmethod
    async def get_by_id(db: AsyncSession, attempt_id: UUID) -> QuizAttempt | None:
        """Fetch a quiz attempt by ID, eagerly loading its quiz, questions, and answers."""
        query = (
            select(QuizAttempt)
            .where(
                QuizAttempt.attempt_id == attempt_id,
                QuizAttempt.is_deleted.is_(False)
            )
            .options(
                selectinload(QuizAttempt.quiz).selectinload(Quiz.questions),
                selectinload(QuizAttempt.answers).selectinload(QuizAnswer.question)
            )
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def submit_attempt(db: AsyncSession, attempt: QuizAttempt, answers: list[QuizAnswer]) -> QuizAttempt:
        """Save a submitted quiz attempt along with its answers in a single transaction."""
        from fastapi import HTTPException
        query = select(QuizAnswer.answer_id).where(
            QuizAnswer.attempt_id == attempt.attempt_id,
            QuizAnswer.is_deleted.is_(False)
        ).limit(1)
        existing_answers = await db.execute(query)
        if existing_answers.scalar_one_or_none() is not None:
            raise HTTPException(
                status_code=400,
                detail="This quiz attempt has already been submitted."
            )

        db.add(attempt)
        for answer in answers:
            db.add(answer)
        await db.commit()
        await db.refresh(attempt)
        return attempt

    @staticmethod
    async def get_all_for_student_quiz(db: AsyncSession, student_id: UUID, quiz_id: UUID) -> list[QuizAttempt]:
        """Fetch all attempts by a student for a specific quiz, ordered by most recent."""
        query = (
            select(QuizAttempt)
            .where(
                QuizAttempt.student_id == student_id,
                QuizAttempt.quiz_id == quiz_id,
                QuizAttempt.is_deleted.is_(False)
            )
            .order_by(QuizAttempt.started_at.desc())
        )
        result = await db.execute(query)
        return list(result.scalars().all())

    @staticmethod
    async def has_passed_quiz(db: AsyncSession, student_id: UUID, quiz_id: UUID) -> bool:
        """Returns True if the student has ANY passed attempt for this quiz (best-score rule)."""
        query = select(1).where(
            QuizAttempt.student_id == student_id,
            QuizAttempt.quiz_id == quiz_id,
            QuizAttempt.result_status == QuizResultStatusEnum.PASSED,
            QuizAttempt.is_deleted.is_(False),
        )
        result = await db.execute(query)
        return result.first() is not None

    @staticmethod
    async def has_any_attempt(db: AsyncSession, quiz_id: UUID) -> bool:
        """Returns True if the quiz has any attempts."""
        query = select(QuizAttempt.attempt_id).where(
            QuizAttempt.quiz_id == quiz_id,
            QuizAttempt.is_deleted.is_(False)
        ).limit(1)
        result = await db.execute(query)
        return result.scalar_one_or_none() is not None
