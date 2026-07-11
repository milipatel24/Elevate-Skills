from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.category import Category
from app.models.course import Course
from app.models.instructor_profile import InstructorProfile
from app.models.lesson import Lesson
from app.models.section import Section
from app.models.subcategory import SubCategory
from app.models.user import User


class AdminCourseRepository:

    @staticmethod
    async def get_all_courses(
        db: AsyncSession,
        status: str | None,
        instructor_id: UUID | None,
        category_id: UUID | None,
        search: str | None,
        page: int,
        limit: int,
    ) -> tuple[list[Course], int]:
        """Fetch paginated courses for admin panel with optional filters."""

        filters = [Course.is_deleted.is_(False)]

        if status:
            filters.append(Course.course_status == status)

        if instructor_id:
            filters.append(Course.instructor_id == instructor_id)

        if category_id:
            filters.append(Course.category_id == category_id)

        if search:
            filters.append(Course.title.ilike(f"%{search.strip()}%"))

        count_stmt = (
            select(func.count())
            .select_from(Course)
            .where(*filters)
        )
        total_records = await db.scalar(count_stmt) or 0

        stmt = (
            select(Course)
            .options(
                selectinload(Course.instructor).selectinload(InstructorProfile.user),
                selectinload(Course.category),
                selectinload(Course.sub_category),
            )
            .where(*filters)
            .order_by(Course.created_at.desc())
            .offset((page - 1) * limit)
            .limit(limit)
        )

        result = await db.execute(stmt)
        return list(result.scalars().all()), total_records

    @staticmethod
    async def get_course_by_id(
        db: AsyncSession,
        course_id: UUID,
    ) -> Course | None:
        """Fetch full course detail with all relationships for admin review."""

        stmt = (
            select(Course)
            .options(
                selectinload(Course.instructor).selectinload(InstructorProfile.user),
                selectinload(Course.category),
                selectinload(Course.sub_category),
                selectinload(Course.sections).selectinload(Section.lessons),
                selectinload(Course.quiz),
            )
            .where(
                Course.course_id == course_id,
                Course.is_deleted.is_(False),
            )
        )

        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    @staticmethod
    async def save(db: AsyncSession, course: Course) -> Course:
        """Save course changes to DB and return updated record."""

        await db.commit()
        await db.refresh(course)
        return course