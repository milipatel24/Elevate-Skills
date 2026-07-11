from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import CourseStatusEnum
from app.models.user import User
from app.repositories.admin_course_repository import AdminCourseRepository
from app.utils.pagination import paginate
from app.utils.response import success_response


class AdminCourseService:

    @staticmethod
    async def get_all_courses(
        db: AsyncSession,
        status: str | None,
        instructor_id: UUID | None,
        category_id: UUID | None,
        search: str | None,
        page: int,
        limit: int,
    ):
        """Fetch paginated courses for the admin panel."""

        courses, total_records = await AdminCourseRepository.get_all_courses(
            db=db,
            status=status,
            instructor_id=instructor_id,
            category_id=category_id,
            search=search,
            page=page,
            limit=limit,
        )

        return success_response(
            message="Courses fetched successfully",
            data={
                "courses": [
                    {
                        "course_id": str(course.course_id),
                        "title": course.title,
                        "thumbnail_url": course.thumbnail_url,
                        "price": float(course.price) if course.price else None,
                        "level": course.level.value if course.level else None,
                        "language": course.language,
                        "course_status": course.course_status.value,
                        "duration_minutes": course.duration_minutes,
                        "category": course.category.category_name if course.category else None,
                        "sub_category": course.sub_category.sub_category_name if course.sub_category else None,
                        "instructor_name": course.instructor.user.full_name,
                        "created_at": course.created_at,
                    }
                    for course in courses
                ],
                "pagination": paginate(
                    page=page,
                    limit=limit,
                    total_records=total_records,
                ),
            },
        )

    @staticmethod
    async def get_course_detail(
        db: AsyncSession,
        course_id: UUID,
    ):
        """Fetch full course detail including sections, lessons and quiz."""

        course = await AdminCourseRepository.get_course_by_id(
            db=db,
            course_id=course_id,
        )

        if course is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Course not found",
            )

        return success_response(
            message="Course fetched successfully",
            data={
                "course_id": str(course.course_id),
                "title": course.title,
                "description": course.description,
                "short_description": course.short_description,
                "thumbnail_url": course.thumbnail_url,
                "price": float(course.price) if course.price else None,
                "discount_percentage": float(course.discount_percentage) if course.discount_percentage else None,
                "level": course.level.value if course.level else None,
                "language": course.language,
                "duration_minutes": course.duration_minutes,
                "course_status": course.course_status.value,
                "published_at": course.published_at,
                "approved_at": course.approved_at,
                "category": course.category.category_name if course.category else None,
                "sub_category": course.sub_category.sub_category_name if course.sub_category else None,
                "instructor": {
                    "instructor_profile_id": str(course.instructor.instructor_profile_id),
                    "full_name": course.instructor.user.full_name,
                    "email": course.instructor.user.email,
                    "expertise": course.instructor.expertise,
                },
                "sections": [
                    {
                        "section_id": str(section.section_id),
                        "title": section.title,
                        "sort_order": section.sort_order,
                        "lessons": [
                            {
                                "lesson_id": str(lesson.lesson_id),
                                "title": lesson.title,
                                "is_preview": lesson.is_preview,
                                "sort_order": lesson.sort_order,
                            }
                            for lesson in sorted(section.lessons, key=lambda l: l.sort_order)
                        ],
                    }
                    for section in sorted(course.sections, key=lambda s: s.sort_order)
                ],
                "quiz": {
                    "quiz_id": str(course.quiz.quiz_id),
                    "title": course.quiz.title,
                    "total_marks": course.quiz.total_marks,
                    "passing_marks": course.quiz.passing_marks,
                    "time_limit_minutes": course.quiz.time_limit_minutes,
                } if course.quiz else None,
            },
        )

    @staticmethod
    async def approve_course(
        db: AsyncSession,
        course_id: UUID,
        admin_user: User,
    ):
        """Approve a pending course and publish it immediately."""

        course = await AdminCourseRepository.get_course_by_id(db=db, course_id=course_id)

        if course is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Course not found",
            )

        # only pending courses can be approved
        if course.course_status != CourseStatusEnum.PENDING_APPROVAL:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only pending courses can be approved",
            )

        now = datetime.now(timezone.utc)
        course.course_status = CourseStatusEnum.PUBLISHED
        course.approved_by = admin_user.user_id
        course.approved_at = now
        course.published_at = now
        course.updated_by = admin_user.user_id

        course = await AdminCourseRepository.save(db=db, course=course)

        return success_response(
            message="Course approved and published successfully",
            data={
                "course_id": str(course.course_id),
                "title": course.title,
                "course_status": course.course_status.value,
                "approved_at": course.approved_at,
            },
        )

    @staticmethod
    async def reject_course(
        db: AsyncSession,
        course_id: UUID,
        reason: str,
        admin_user: User,
    ):
        """Reject a pending course with a reason."""

        course = await AdminCourseRepository.get_course_by_id(db=db, course_id=course_id)

        if course is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Course not found",
            )

        # only pending courses can be rejected
        if course.course_status != CourseStatusEnum.PENDING_APPROVAL:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only pending courses can be rejected",
            )

        course.course_status = CourseStatusEnum.REJECTED
        course.rejection_reason = reason
        course.updated_by = admin_user.user_id

        course = await AdminCourseRepository.save(db=db, course=course)

        return success_response(
            message="Course rejected successfully",
            data={
                "course_id": str(course.course_id),
                "title": course.title,
                "course_status": course.course_status.value,
                "reason": reason,
            },
        )

    @staticmethod
    async def request_course_changes(
        db: AsyncSession,
        course_id: UUID,
        feedback: str,
        admin_user: User,
    ):
        """Request changes on a pending course with feedback."""

        course = await AdminCourseRepository.get_course_by_id(db=db, course_id=course_id)

        if course is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Course not found",
            )

        # only pending courses can have changes requested
        if course.course_status != CourseStatusEnum.PENDING_APPROVAL:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only pending courses can have changes requested",
            )

        course.course_status = CourseStatusEnum.CHANGES_REQUESTED
        course.admin_feedback = feedback
        course.updated_by = admin_user.user_id

        course = await AdminCourseRepository.save(db=db, course=course)

        return success_response(
            message="Changes requested successfully",
            data={
                "course_id": str(course.course_id),
                "title": course.title,
                "course_status": course.course_status.value,
                "feedback": feedback,
            },
        )