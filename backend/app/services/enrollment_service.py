from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import CourseStatusEnum, EnrollmentStatusEnum, LessonProgressStatusEnum
from app.models.enrollment import Enrollment
from app.repositories.enrollment_repository import EnrollmentRepository
from app.repositories.course_repository import CourseRepository
from app.schemas.lesson.progress import (
    CourseInEnrollmentResponse,
    EnrollmentListItemResponse,
    LessonInEnrollmentDetailResponse,
    SectionInEnrollmentDetailResponse,
    CourseInEnrollmentDetailResponse,
    EnrollmentDetailResponse,
    EnrollmentStatusResponse,
    PaymentRequiredResponse,
    EnrollSuccessResponse,
)


class EnrollmentService:

    @staticmethod
    async def get_my_enrollments(db: AsyncSession, user_id: UUID) -> list[EnrollmentListItemResponse]:
        """Fetch all enrolled courses with progress for the student."""
        student_profile_id = await EnrollmentRepository.get_student_profile_id(db, user_id)
        if not student_profile_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student profile not found."
            )

        enrollments = await EnrollmentRepository.get_enrollments_by_student(db, student_profile_id)
        
        result = []
        for e in enrollments:
            result.append(EnrollmentListItemResponse(
                enrollment_id=e.enrollment_id,
                enrollment_status=e.enrollment_status.value,
                progress_percentage=float(e.progress_percentage) if e.progress_percentage is not None else 0.0,
                completed_at=e.completed_at,
                enrolled_at=e.created_at,
                course=CourseInEnrollmentResponse(
                    course_id=e.course.course_id,
                    title=e.course.title,
                    thumbnail_url=e.course.thumbnail_url,
                    level=e.course.level.value if e.course.level else None,
                    language=e.course.language,
                    duration_minutes=e.course.duration_minutes,
                    category=e.course.category.category_name if e.course.category else None,
                    instructor_name=e.course.instructor.user.full_name if e.course.instructor and e.course.instructor.user else None
                )
            ))
            
        return result

    @staticmethod
    async def get_enrollment_detail(db: AsyncSession, enrollment_id: UUID, user_id: UUID) -> EnrollmentDetailResponse:
        """Fetch a single enrollment detail including sections and lesson completion status."""
        student_profile_id = await EnrollmentRepository.get_student_profile_id(db, user_id)
        if not student_profile_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student profile not found."
            )

        enrollment = await EnrollmentRepository.get_enrollment_by_id(db, enrollment_id, student_profile_id)
        if not enrollment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Enrollment not found."
            )
            
        # map completed lessons for easy lookup
        completed_lessons = {
            lp.lesson_id for lp in enrollment.lesson_progress
            if lp.status == LessonProgressStatusEnum.COMPLETED and not getattr(lp, "is_deleted", False)
        }
        
        # build sections and lessons structure
        sections_data = []
        # sort sections by sort_order
        sections = sorted(
            [s for s in enrollment.course.sections if not getattr(s, "is_deleted", False)],
            key=lambda s: s.sort_order
        )
        for section in sections:
            lessons_data = []
            lessons = sorted(
                [l for l in section.lessons if not getattr(l, "is_deleted", False)],
                key=lambda l: l.sort_order
            )
            for lesson in lessons:
                lessons_data.append(LessonInEnrollmentDetailResponse(
                    lesson_id=lesson.lesson_id,
                    title=lesson.title,
                    sort_order=lesson.sort_order,
                    is_preview=lesson.is_preview,
                    is_completed=lesson.lesson_id in completed_lessons
                ))
                
            sections_data.append(SectionInEnrollmentDetailResponse(
                section_id=section.section_id,
                title=section.title,
                sort_order=section.sort_order,
                lessons=lessons_data
            ))

        return EnrollmentDetailResponse(
            enrollment_id=enrollment.enrollment_id,
            enrollment_status=enrollment.enrollment_status.value,
            progress_percentage=float(enrollment.progress_percentage) if enrollment.progress_percentage is not None else 0.0,
            completed_at=enrollment.completed_at,
            enrolled_at=enrollment.created_at,
            course=CourseInEnrollmentDetailResponse(
                course_id=enrollment.course.course_id,
                title=enrollment.course.title,
                thumbnail_url=enrollment.course.thumbnail_url,
                level=enrollment.course.level.value if enrollment.course.level else None,
                language=enrollment.course.language,
                duration_minutes=enrollment.course.duration_minutes,
                category=enrollment.course.category.category_name if enrollment.course.category else None,
                instructor_name=enrollment.course.instructor.user.full_name if enrollment.course.instructor and enrollment.course.instructor.user else None,
                sections=sections_data
            )
        )

    @staticmethod
    async def get_enrollment_status(db: AsyncSession, user_id: UUID, course_id: UUID) -> EnrollmentStatusResponse:
        """Check if a student is currently enrolled in a specific course."""
        student_profile_id = await EnrollmentRepository.get_student_profile_id(db, user_id)
        if not student_profile_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student profile not found."
            )

        enrollment = await EnrollmentRepository.get_enrollment_by_course(db, student_profile_id, course_id)
        
        return EnrollmentStatusResponse(
            course_id=course_id,
            is_enrolled=enrollment is not None,
            enrollment_id=enrollment.enrollment_id if enrollment else None,
            enrollment_status=enrollment.enrollment_status.value if enrollment else None
        )

    @staticmethod
    async def enroll_in_course(db: AsyncSession, course_id: UUID, user_id: UUID) -> PaymentRequiredResponse | EnrollSuccessResponse:
        """Enroll the current student in a course. Free courses enroll directly; paid courses return a payment_required response instead."""
        # Resolve student profile
        student_profile_id = await EnrollmentRepository.get_student_profile_id(db, user_id)
        if not student_profile_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student profile not found."
            )

        # Confirm the course exists and is published
        course = await CourseRepository.get_by_id(db, course_id)
        if not course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Course not found."
            )
        
        if course.course_status != CourseStatusEnum.PUBLISHED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This course is not available for enrollment."
            )

        # Price check
        price = float(course.price) if course.price is not None else 0.0
        if price > 0:
            return PaymentRequiredResponse(
                enrolled=False,
                payment_required=True,
                message="Payment integration is coming soon. Please explore our free courses for now.",
                course_id=course_id,
                price=price,
            )

        # Check for an existing enrollment
        existing_enrollment = await EnrollmentRepository.get_enrollment_by_course(db, student_profile_id, course_id)
        if existing_enrollment:
            return EnrollSuccessResponse(
                enrollment_id=existing_enrollment.enrollment_id,
                course_id=existing_enrollment.course_id,
                enrollment_status=existing_enrollment.enrollment_status.value,
                message="Already enrolled in this course."
            )

        # Create the enrollment
        new_enrollment = Enrollment(
            student_id=student_profile_id,
            course_id=course_id,
            enrollment_status=EnrollmentStatusEnum.ACTIVE,
            progress_percentage=0.00,
            completed_at=None,
            created_by=student_profile_id,
        )
        
        enrollment = await EnrollmentRepository.create(db, new_enrollment)

        # Return response
        return EnrollSuccessResponse(
            enrollment_id=enrollment.enrollment_id,
            course_id=enrollment.course_id,
            enrollment_status=enrollment.enrollment_status.value,
            message="Enrolled successfully."
        )
