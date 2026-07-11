from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.dependencies import require_roles
from app.models.enums import RoleNameEnum
from app.models.user import User
from app.services.enrollment_service import EnrollmentService
from app.services.progress_service import ProgressService
from app.schemas.lesson.progress import OverallProgressResponse, ProgressUpdateResponse
from app.utils.response import success_response

router = APIRouter(tags=["Student Enrollments"])


@router.get("/student/enrollments")
async def get_my_enrollments(current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)), db: AsyncSession = Depends(get_db)):
    """List all enrolled courses for the student."""
    data = await EnrollmentService.get_my_enrollments(db, current_user.user_id)
    return success_response(
        message="Enrollments fetched successfully",
        data={"enrollments": [item.model_dump() for item in data]}
    )


@router.get("/student/enrollments/{enrollment_id}")
async def get_enrollment_detail(enrollment_id: UUID, current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)), db: AsyncSession = Depends(get_db)):
    """Fetch single enrollment detail."""
    data = await EnrollmentService.get_enrollment_detail(db, enrollment_id, current_user.user_id)
    return success_response(
        message="Enrollment detail fetched successfully",
        data=data.model_dump()
    )


@router.get("/student/courses/{course_id}/enrollment-status")
async def get_enrollment_status(course_id: UUID, current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)), db: AsyncSession = Depends(get_db)):
    """Check if student is enrolled in a specific course."""
    data = await EnrollmentService.get_enrollment_status(db, current_user.user_id, course_id)
    return success_response(
        message="Enrollment status fetched successfully",
        data=data.model_dump()
    )


@router.get("/student/enrollments/{enrollment_id}/progress")
async def get_student_progress(enrollment_id: UUID, current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)), db: AsyncSession = Depends(get_db)):
    """Get overall progress and lesson completion status for a specific enrollment."""
    data = await ProgressService.get_progress(db, enrollment_id, current_user.user_id)
    return success_response(
        message="Progress fetched successfully",
        data=data.model_dump()
    )


@router.patch("/student/enrollments/{enrollment_id}/lessons/{lesson_id}/complete")
async def mark_lesson_complete(enrollment_id: UUID, lesson_id: UUID, current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)), db: AsyncSession = Depends(get_db)):
    """Mark a lesson as completed for the student's enrollment."""
    data = await ProgressService.mark_complete(db, enrollment_id, lesson_id, current_user.user_id)
    return success_response(
        message=data.message,
        data={"status": data.status}
    )


@router.patch("/student/enrollments/{enrollment_id}/lessons/{lesson_id}/incomplete")
async def mark_lesson_incomplete(enrollment_id: UUID, lesson_id: UUID, current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)), db: AsyncSession = Depends(get_db)):
    """Mark a lesson as not started (incomplete) for the student's enrollment."""
    data = await ProgressService.mark_incomplete(db, enrollment_id, lesson_id, current_user.user_id)
    return success_response(
        message=data.message,
        data={"status": data.status}
    )


@router.post("/student/courses/{course_id}/enroll")
async def enroll_in_course(course_id: UUID, current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)), db: AsyncSession = Depends(get_db)):
    """Enroll the current student in a course. Free courses enroll directly; paid courses return a payment_required response instead."""
    data = await EnrollmentService.enroll_in_course(db, course_id, current_user.user_id)
    return success_response(
        message=data.message,
        data=data.model_dump()
    )
