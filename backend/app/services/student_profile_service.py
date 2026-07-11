from sqlalchemy.ext.asyncio import AsyncSession

from app.models.student_profile import StudentProfile
from app.models.user import User
from app.repositories.student_profile_repository import (
    StudentProfileRepository,
)
from app.schemas.student.student_profile_schema import (
    StudentProfileUpdate,
)


class StudentProfileService:

    @staticmethod
    async def get_profile(db: AsyncSession, current_user: User):
        """
        Retrieve the student profile associated with the given user.
        Returns the profile if found, otherwise returns None.
        """

        return await StudentProfileRepository.get_by_user_id(
            db,
            current_user.user_id
        )

    @staticmethod
    async def update_profile(db: AsyncSession, current_user: User, profile_data: StudentProfileUpdate):
        """
        Update the student profile with the provided data.
        Validates the existence of the profile and applies updates to the fields.
        Returns the updated profile or raises an error if the profile is not found.
        """

        student_profile = (
            await StudentProfileRepository.get_by_user_id(
                db,
                current_user.user_id
            )
        )

        if not student_profile:
            raise ValueError("Student profile not found")

        update_data = profile_data.model_dump(
            exclude_unset=True
        )

        for field, value in update_data.items():
            setattr(student_profile, field, value)

        return await StudentProfileRepository.update(
            db,
            student_profile
        )