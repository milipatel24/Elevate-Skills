from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.student_profile import StudentProfile


class StudentProfileRepository:

    @staticmethod
    async def get_by_user_id(db: AsyncSession, user_id: UUID) -> StudentProfile | None:
        """
        Fetch a student profile by the associated user ID.
        Returns the profile if found, otherwise returns None.
        """

        stmt = select(StudentProfile).where(
            StudentProfile.user_id == user_id
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()

    @staticmethod
    async def update(db: AsyncSession, student_profile: StudentProfile) -> StudentProfile:
        """
        Update the given student profile in the database.
        Commits the transaction and refreshes the instance to reflect any database changes.
        Returns the updated student profile.
        """

        await db.commit()
        await db.refresh(student_profile)

        return student_profile