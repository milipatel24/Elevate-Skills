from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import inspect

from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.enums import EnrollmentStatusEnum
from app.models.instructor_profile import InstructorProfile
from app.models.section import Section
from app.models.lesson import Lesson
from app.models.student_profile import StudentProfile


class EnrollmentRepository:

    @staticmethod
    async def get_student_profile_id(db: AsyncSession, user_id: UUID) -> UUID | None:
        """Fetch the student profile id for a given user id."""
        query = select(StudentProfile.student_profile_id).where(
            StudentProfile.user_id == user_id
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()
        
    @staticmethod
    async def get_enrollments_by_student(db: AsyncSession, student_id: UUID) -> list[Enrollment]:
        """Fetch all non-deleted enrollments for a student, with course and instructor data."""
        # load course and relations to avoid extra queries
        query = (
            select(Enrollment)
            .where(
                Enrollment.student_id == student_id,
                Enrollment.is_deleted == False
            )
            .options(
                selectinload(Enrollment.course).selectinload(Course.instructor).selectinload(InstructorProfile.user),
                selectinload(Enrollment.course).selectinload(Course.category),
            )
        )
        result = await db.execute(query)
        return list(result.scalars().all())

    @staticmethod
    async def get_enrollment_by_id(db: AsyncSession, enrollment_id: UUID, student_id: UUID) -> Enrollment | None:
        """Fetch a single enrollment by id for a specific student, including course sections and lessons."""
        # load course sections, lessons and lesson_progress to build detailed response
        query = (
            select(Enrollment)
            .where(
                Enrollment.enrollment_id == enrollment_id,
                Enrollment.student_id == student_id,
                Enrollment.is_deleted == False
            )
            .options(
                selectinload(Enrollment.course).selectinload(Course.instructor).selectinload(InstructorProfile.user),
                selectinload(Enrollment.course).selectinload(Course.category),
                selectinload(Enrollment.course).selectinload(Course.sections).selectinload(Section.lessons).selectinload(Lesson.lesson_videos),
                selectinload(Enrollment.course).selectinload(Course.sections).selectinload(Section.lessons).selectinload(Lesson.lesson_articles),
                selectinload(Enrollment.lesson_progress)
            )
            .execution_options(populate_existing=True)
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def is_lesson_in_enrollment(db: AsyncSession, enrollment_id: UUID, lesson_id: UUID) -> bool:
        """Verify at DB level if a lesson belongs to the course associated with an enrollment."""
        query = (
            select(1)
            .select_from(Enrollment)
            .join(Course, Course.course_id == Enrollment.course_id)
            .join(Section, Section.course_id == Course.course_id)
            .join(Lesson, Lesson.section_id == Section.section_id)
            .where(
                Enrollment.enrollment_id == enrollment_id,
                Lesson.lesson_id == lesson_id,
                Enrollment.is_deleted.is_(False),
                Course.is_deleted.is_(False),
                Section.is_deleted.is_(False),
                Lesson.is_deleted.is_(False)
            )
        )
        result = await db.execute(query)
        return result.first() is not None

    @staticmethod
    async def get_enrollment_by_course(db: AsyncSession, student_id: UUID, course_id: UUID) -> Enrollment | None:
        """Check if a student is enrolled in a specific course."""
        query = select(Enrollment).where(
            Enrollment.student_id == student_id,
            Enrollment.course_id == course_id,
            Enrollment.is_deleted == False
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    def extract_active_lessons(enrollment: Enrollment) -> list[Lesson]:
        """
        Flatten active (non-deleted) lessons from an enrollment's course hierarchy.

        Requires enrollment.course/sections/lessons to be eager-loaded
        (see get_enrollment_by_id). Raises ValueError if not.
        """
        state = inspect(enrollment)
        if "course" in state.unloaded:
            raise ValueError(
                "extract_active_lessons() requires 'enrollment.course' to be eager-loaded. "
                "Use EnrollmentRepository.get_enrollment_by_id() or an equivalent eager-loaded query."
            )

        active_lessons = []
        if not enrollment.course or getattr(enrollment.course, "is_deleted", False):
            return active_lessons

        course_state = inspect(enrollment.course)
        if "sections" in course_state.unloaded:
            raise ValueError(
                "extract_active_lessons() requires 'enrollment.course.sections' to be eager-loaded."
            )

        sections = sorted(
            [s for s in enrollment.course.sections if not getattr(s, "is_deleted", False)],
            key=lambda x: x.sort_order
        )
        
        for section in sections:
            section_state = inspect(section)
            if "lessons" in section_state.unloaded:
                raise ValueError(
                    "extract_active_lessons() requires 'section.lessons' to be eager-loaded for all sections."
                )
            lessons = sorted(
                [l for l in section.lessons if not getattr(l, "is_deleted", False)],
                key=lambda x: x.sort_order
            )
            active_lessons.extend(lessons)
            
        return active_lessons

    @staticmethod
    async def create(db: AsyncSession, enrollment: Enrollment) -> Enrollment:
        """Create a new enrollment."""
        db.add(enrollment)
        await db.commit()
        await db.refresh(enrollment)
        return enrollment

    @staticmethod
    async def update_completion(
        db: AsyncSession,
        enrollment: Enrollment,
        progress_percentage: float,
        completed_at,
        updated_by: UUID,
    ) -> Enrollment:
        """Persist derived course completion fields for an enrollment."""
        enrollment.progress_percentage = progress_percentage
        enrollment.completed_at = completed_at
        enrollment.enrollment_status = (
            EnrollmentStatusEnum.COMPLETED
            if progress_percentage >= 100
            else EnrollmentStatusEnum.ACTIVE
        )
        enrollment.updated_by = updated_by
        db.add(enrollment)
        await db.commit()
        await db.refresh(enrollment)
        return enrollment
