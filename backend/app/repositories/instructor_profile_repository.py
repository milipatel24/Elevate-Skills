from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.instructor_profile import InstructorProfile


class InstructorProfileRepository:

    @staticmethod
    async def get_by_user_id(db: AsyncSession, user_id: UUID) -> InstructorProfile | None:
        """
        Fetch an instructor profile by the associated user ID.
        Returns the profile if found, otherwise returns None.
        """

        stmt = select(InstructorProfile).where(
            InstructorProfile.user_id == user_id
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()

    @staticmethod
    async def update(db: AsyncSession, profile: InstructorProfile) -> InstructorProfile:
        """
        Update the given instructor profile in the database.
        Commits the transaction and refreshes the instance to reflect any database changes.
        Returns the updated instructor profile.
        """

        await db.commit()
        await db.refresh(profile)

        return profile

    @staticmethod
    async def get_public_profile_by_id(db: AsyncSession, instructor_id: UUID) -> InstructorProfile | None:
        """
        Fetch an instructor profile by its ID, with the user joined.
        """
        from sqlalchemy.orm import joinedload
        stmt = select(InstructorProfile).options(joinedload(InstructorProfile.user)).where(
            InstructorProfile.instructor_profile_id == instructor_id
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()