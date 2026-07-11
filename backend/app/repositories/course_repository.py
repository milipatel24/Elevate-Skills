from sqlalchemy.orm import selectinload
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.course import Course
from app.models.enums import CourseStatusEnum
from app.models.enums import CourseLevelEnum


class CourseRepository:

    @staticmethod
    async def create(db: AsyncSession, course: Course) -> Course:
        """
        Create a new course.
        """
        
        db.add(course)

        await db.commit()

        await db.refresh(course)

        return course
    

    @staticmethod   
    async def get_by_id(db: AsyncSession, course_id: UUID) -> Course | None:
        """
        Get a course by its ID.
        """
        stmt = (
            select(Course)
            .where(
                Course.course_id == course_id,
                Course.is_deleted.is_(False),
            )
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()
    

    @staticmethod
    async def get_by_instructor(db: AsyncSession, instructor_id: UUID, offset: int, limit: int, status: CourseStatusEnum | None = None, search: str | None = None) -> list[Course]:
        """
        Get courses by instructor ID with optional status filter and search.
        """
        stmt = (
            select(Course)
            .where(
                Course.instructor_id == instructor_id,
                Course.is_deleted.is_(False),
            )
            .order_by(Course.created_at.desc())
            .offset(offset)
            .limit(limit)
        )

        if status is not None:
            stmt = stmt.where(
                Course.course_status == status
            )

        if search:
            stmt = stmt.where(
                Course.title.ilike(f"%{search}%")
            )

        result = await db.execute(stmt)

        return list(result.scalars().all())
    

    @staticmethod
    async def count_by_instructor(db: AsyncSession, instructor_id: UUID, status: CourseStatusEnum | None = None, search: str | None = None) -> int:
        """
        Count total courses by instructor ID with optional status filter and search.
        """
        
        stmt = (
            select(func.count(Course.course_id))
            .where(
                Course.instructor_id == instructor_id,
                Course.is_deleted.is_(False),
            )
        )

        if status is not None:
            stmt = stmt.where(
                Course.course_status == status
            )

        if search:
            stmt = stmt.where(
                Course.title.ilike(f"%{search}%")
            )

        result = await db.execute(stmt)

        return result.scalar_one()

    
    @staticmethod
    async def soft_delete(db: AsyncSession, course: Course) -> Course:
        """
        Soft delete a course by setting is_deleted to True.
        """
        
        db.add(course)
        await db.commit()
        await db.refresh(course)
        return course


    @staticmethod
    async def update(db: AsyncSession, course: Course) -> Course:
        """
        Update an existing course.
        """
        db.add(course)
        await db.commit()
        await db.refresh(course)
        return course


    @staticmethod
    async def get_public_courses(
        db: AsyncSession,
        offset: int,
        limit: int,
        category_id: UUID | None = None,
        sub_category_id: UUID | None = None,
        level: CourseLevelEnum | None = None,
        language: str | None = None,
        search: str | None = None,
        instructor_id: UUID | None = None,
    ) -> list[Course]:
        """
        Get published courses for public listing.
        """

        stmt = (
            select(Course)
            .where(
                Course.course_status == CourseStatusEnum.PUBLISHED,
                Course.is_deleted.is_(False),
            )
            .order_by(Course.published_at.desc())
        )

        if category_id:
            stmt = stmt.where(
                Course.category_id == category_id
            )

        if sub_category_id:
            stmt = stmt.where(
                Course.sub_category_id == sub_category_id
            )

        if level:
            stmt = stmt.where(
                Course.level == level
            )

        if instructor_id:
            stmt = stmt.where(
                Course.instructor_id == instructor_id
            )

        if language:
            stmt = stmt.where(
                Course.language.ilike(f"%{language}%")
            )

        if search:
            stmt = stmt.where(
                Course.title.ilike(f"%{search}%")
            )

        stmt = stmt.offset(offset).limit(limit)

        result = await db.execute(stmt)

        return list(result.scalars().all())


    @staticmethod
    async def count_public_courses(
        db: AsyncSession,
        category_id: UUID | None = None,
        sub_category_id: UUID | None = None,
        level: CourseLevelEnum | None = None,
        language: str | None = None,
        search: str | None = None,
        instructor_id: UUID | None = None,
    ) -> int:
        """
        Count published courses for public listing.
        """

        stmt = (
            select(func.count(Course.course_id))
            .where(
                Course.course_status == CourseStatusEnum.PUBLISHED,
                Course.is_deleted.is_(False),
            )
        )

        if category_id:
            stmt = stmt.where(
                Course.category_id == category_id
            )

        if sub_category_id:
            stmt = stmt.where(
                Course.sub_category_id == sub_category_id
            )

        if level:
            stmt = stmt.where(
                Course.level == level
            )

        if instructor_id:
            stmt = stmt.where(
                Course.instructor_id == instructor_id
            )

        if language:
            stmt = stmt.where(
                Course.language.ilike(f"%{language}%")
            )

        if search:
            stmt = stmt.where(
                Course.title.ilike(f"%{search}%")
            )

        result = await db.execute(stmt)

        return result.scalar_one()


    @staticmethod
    async def get_public_course_by_id(db: AsyncSession, course_id: UUID) -> Course | None:
        """
        Get single published course.
        """

        stmt = (
            select(Course)
            .where(
                Course.course_id == course_id,
                Course.course_status == CourseStatusEnum.PUBLISHED,
                Course.is_deleted.is_(False),
            )
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()