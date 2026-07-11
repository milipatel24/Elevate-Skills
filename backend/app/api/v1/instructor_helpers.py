from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.instructor_profile_repository import InstructorProfileRepository


async def get_instructor_profile_id(db: AsyncSession, user_id: UUID) -> UUID:
    """Fetch instructor profile ID for the current user."""
    instructor_profile = await InstructorProfileRepository.get_by_user_id(
        db=db,
        user_id=user_id,
    )
    if not instructor_profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Instructor profile not found.",
        )
    return instructor_profile.instructor_profile_id
