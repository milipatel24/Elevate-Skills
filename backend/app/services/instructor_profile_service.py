from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.instructor_profile_repository import (
    InstructorProfileRepository,
)
from app.schemas.instructor.instructor_profile_schema import (
    InstructorProfileUpdate,
)


class InstructorProfileService:

    @staticmethod
    async def get_profile(db: AsyncSession, current_user: User):
        """
        Retrieve the instructor profile associated with the given user.
        Returns the profile if found, otherwise returns None.
        """

        return await InstructorProfileRepository.get_by_user_id(
            db,
            current_user.user_id,
        )

    @staticmethod
    async def update_profile(db: AsyncSession, current_user: User, profile_data: InstructorProfileUpdate):
        """
        Update the instructor profile with the provided data.
        Validates the existence of the profile and applies updates to the fields.
        Returns the updated profile or raises an error if the profile is not found.
        """

        profile = await InstructorProfileRepository.get_by_user_id(
            db,
            current_user.user_id,
        )

        if not profile:
            raise ValueError("Instructor profile not found")

        update_data = profile_data.model_dump(
            exclude_unset=True
        )

        for field, value in update_data.items():
            setattr(profile, field, value)

        return await InstructorProfileRepository.update(
            db,
            profile,
        )

    @staticmethod
    async def get_public_profile(db: AsyncSession, instructor_id):
        """
        Retrieve the public profile details of an instructor by their profile ID.
        """
        profile = await InstructorProfileRepository.get_public_profile_by_id(db, instructor_id)
        if not profile:
            from fastapi import HTTPException, status
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Instructor profile not found.")

        # Map to PublicInstructorProfileResponse schema (which expects full_name etc)
        from app.schemas.instructor.instructor_profile_schema import PublicInstructorProfileResponse
        
        return PublicInstructorProfileResponse(
            instructor_profile_id=profile.instructor_profile_id,
            full_name=profile.user.full_name,
            profile_image=profile.user.profile_image,
            qualification=profile.qualification,
            expertise=profile.expertise,
            experience_years=profile.experience_years,
            bio=profile.bio,
            linkedin_url=profile.linkedin_url
        )

    @staticmethod
    async def get_instructor_stats(db: AsyncSession, instructor_id):
        from sqlalchemy import select, func, distinct
        from app.models.course import Course
        from app.models.enrollment import Enrollment
        from app.models.quiz import Quiz
        
        # 1. Total Courses
        courses_query = select(func.count(Course.course_id)).where(Course.instructor_id == instructor_id)
        total_courses_result = await db.execute(courses_query)
        total_courses = total_courses_result.scalar() or 0
        
        # 2. Total Students (Distinct users enrolled in instructor's courses)
        students_query = select(func.count(distinct(Enrollment.student_id))).join(Course, Course.course_id == Enrollment.course_id).where(Course.instructor_id == instructor_id)
        total_students_result = await db.execute(students_query)
        total_students = total_students_result.scalar() or 0
        
        # 3. Total Quizzes (Quizzes attached to instructor's courses)
        quizzes_query = select(func.count(Quiz.quiz_id)).join(Course, Course.course_id == Quiz.course_id).where(Course.instructor_id == instructor_id)
        total_quizzes_result = await db.execute(quizzes_query)
        total_quizzes = total_quizzes_result.scalar() or 0
        
        from app.schemas.instructor.instructor_profile_schema import InstructorStatsResponse
        return InstructorStatsResponse(
            total_courses=total_courses,
            total_students=total_students,
            total_quizzes=total_quizzes
        )