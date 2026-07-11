from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.certificate import Certificate
from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.instructor_profile import InstructorProfile
from app.models.platform_setting import PlatformSetting
from app.models.quiz_attempt import QuizAttempt
from app.models.section import Section
from app.models.student_profile import StudentProfile


class CertificateRepository:
    @staticmethod
    async def get_student_profile_id(db: AsyncSession, user_id: UUID) -> UUID | None:
        query = select(StudentProfile.student_profile_id).where(
            StudentProfile.user_id == user_id,
            StudentProfile.is_deleted.is_(False),
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_student_enrollments(db: AsyncSession, student_id: UUID) -> list[Enrollment]:
        query = (
            select(Enrollment)
            .where(
                Enrollment.student_id == student_id,
                Enrollment.is_deleted.is_(False),
            )
            .options(
                selectinload(Enrollment.student).selectinload(StudentProfile.user),
                selectinload(Enrollment.course)
                .selectinload(Course.instructor)
                .selectinload(InstructorProfile.user),
                selectinload(Enrollment.course)
                .selectinload(Course.sections)
                .selectinload(Section.lessons),
                selectinload(Enrollment.course).selectinload(Course.quiz),
                selectinload(Enrollment.lesson_progress),
                selectinload(Enrollment.certificate),
            )
        )
        result = await db.execute(query)
        return list(result.scalars().all())

    @staticmethod
    async def get_student_enrollment_by_id(
        db: AsyncSession,
        enrollment_id: UUID,
        student_id: UUID,
    ) -> Enrollment | None:
        query = (
            select(Enrollment)
            .where(
                Enrollment.enrollment_id == enrollment_id,
                Enrollment.student_id == student_id,
                Enrollment.is_deleted.is_(False),
            )
            .options(
                selectinload(Enrollment.student).selectinload(StudentProfile.user),
                selectinload(Enrollment.course)
                .selectinload(Course.instructor)
                .selectinload(InstructorProfile.user),
                selectinload(Enrollment.course)
                .selectinload(Course.sections)
                .selectinload(Section.lessons),
                selectinload(Enrollment.course).selectinload(Course.quiz),
                selectinload(Enrollment.lesson_progress),
                selectinload(Enrollment.certificate),
            )
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_certificate_by_id(
        db: AsyncSession,
        certificate_id: UUID,
    ) -> Certificate | None:
        query = (
            select(Certificate)
            .where(
                Certificate.certificate_id == certificate_id,
                Certificate.is_deleted.is_(False),
            )
            .options(
                selectinload(Certificate.student).selectinload(StudentProfile.user),
                selectinload(Certificate.course)
                .selectinload(Course.instructor)
                .selectinload(InstructorProfile.user),
                selectinload(Certificate.course)
                .selectinload(Course.sections)
                .selectinload(Section.lessons),
                selectinload(Certificate.course).selectinload(Course.quiz),
                selectinload(Certificate.enrollment)
                .selectinload(Enrollment.course)
                .selectinload(Course.quiz),
                selectinload(Certificate.enrollment)
                .selectinload(Enrollment.course)
                .selectinload(Course.sections)
                .selectinload(Section.lessons),
                selectinload(Certificate.enrollment).selectinload(Enrollment.lesson_progress),
            )
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_certificate_by_student_and_course(
        db: AsyncSession,
        student_id: UUID,
        course_id: UUID,
    ) -> Certificate | None:
        query = (
            select(Certificate)
            .where(
                Certificate.student_id == student_id,
                Certificate.course_id == course_id,
                Certificate.is_deleted.is_(False),
            )
            .options(
                selectinload(Certificate.student).selectinload(StudentProfile.user),
                selectinload(Certificate.course)
                .selectinload(Course.instructor)
                .selectinload(InstructorProfile.user),
                selectinload(Certificate.enrollment),
            )
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_certificate_by_code(
        db: AsyncSession,
        certificate_code: str,
    ) -> Certificate | None:
        query = (
            select(Certificate)
            .where(
                Certificate.certificate_code == certificate_code,
                Certificate.is_deleted.is_(False),
            )
            .options(
                selectinload(Certificate.student).selectinload(StudentProfile.user),
                selectinload(Certificate.course)
                .selectinload(Course.instructor)
                .selectinload(InstructorProfile.user),
                selectinload(Certificate.enrollment),
            )
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_quiz_attempts(
        db: AsyncSession,
        student_id: UUID,
        quiz_id: UUID,
    ) -> list[QuizAttempt]:
        query = (
            select(QuizAttempt)
            .where(
                QuizAttempt.student_id == student_id,
                QuizAttempt.quiz_id == quiz_id,
                QuizAttempt.submitted_at.is_not(None),
                QuizAttempt.is_deleted.is_(False),
            )
            .order_by(QuizAttempt.score.desc(), QuizAttempt.submitted_at.desc())
        )
        result = await db.execute(query)
        return list(result.scalars().all())

    @staticmethod
    async def create(db: AsyncSession, certificate: Certificate) -> Certificate:
        db.add(certificate)
        await db.commit()
        await db.refresh(certificate)
        return certificate

    @staticmethod
    async def get_platform_setting(db: AsyncSession, setting_key: str) -> PlatformSetting | None:
        query = select(PlatformSetting).where(
            PlatformSetting.setting_key == setting_key,
            PlatformSetting.is_deleted.is_(False),
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()
