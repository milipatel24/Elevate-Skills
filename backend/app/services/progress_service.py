from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.lesson_progress import LessonProgress
from app.models.enums import LessonProgressStatusEnum
from app.repositories.enrollment_repository import EnrollmentRepository
from app.repositories.lesson_progress_repository import LessonProgressRepository
from app.schemas.lesson.progress import (
    LessonProgressItemResponse,
    OverallProgressResponse,
    ProgressUpdateResponse,
)


class ProgressService:

    @staticmethod
    async def _verify_enrollment(db: AsyncSession, enrollment_id: UUID, user_id: UUID):
        student_id = await EnrollmentRepository.get_student_profile_id(db, user_id)
        if not student_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student profile not found.")

        enrollment = await EnrollmentRepository.get_enrollment_by_id(db, enrollment_id, student_id)
        if not enrollment:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Enrollment not found.")
            
        return enrollment, student_id

    @staticmethod
    async def get_progress(db: AsyncSession, enrollment_id: UUID, user_id: UUID) -> OverallProgressResponse:
        enrollment, _ = await ProgressService._verify_enrollment(db, enrollment_id, user_id)
        progress_map = ProgressService._progress_map(enrollment)
        lessons_resp = []
        
        active_lessons = EnrollmentRepository.extract_active_lessons(enrollment)
        total_lessons = len(active_lessons)
        completed_lessons = 0
        
        for lesson in active_lessons:
            prog = progress_map.get(lesson.lesson_id)
            status_enum = prog.status if prog else LessonProgressStatusEnum.NOT_STARTED
            completed_at = prog.completed_at if prog else None
            
            if status_enum == LessonProgressStatusEnum.COMPLETED:
                completed_lessons += 1
            
            # compute content_type
            content_type = None
            has_active_video = any(not getattr(v, "is_deleted", False) for v in getattr(lesson, 'lesson_videos', []))
            has_active_article = any(not getattr(a, "is_deleted", False) for a in getattr(lesson, 'lesson_articles', []))
            if has_active_video:
                content_type = "video"
            elif has_active_article:
                content_type = "article"
                
            lessons_resp.append(
                LessonProgressItemResponse(
                    lesson_id=lesson.lesson_id,
                    title=lesson.title,
                    is_preview=lesson.is_preview,
                    sort_order=lesson.sort_order,
                    content_type=content_type,
                    status=status_enum,
                    completed_at=completed_at
                )
            )
                
        progress_percentage = (completed_lessons / total_lessons * 100) if total_lessons > 0 else 0.0
        
        return OverallProgressResponse(
            total_lessons=total_lessons,
            completed_lessons=completed_lessons,
            progress_percentage=round(progress_percentage, 2),
            lessons=lessons_resp,
        )

    @staticmethod
    async def mark_complete(db: AsyncSession, enrollment_id: UUID, lesson_id: UUID, user_id: UUID) -> ProgressUpdateResponse:
        enrollment, student_id = await ProgressService._verify_enrollment(db, enrollment_id, user_id)
        
        lesson_found = await EnrollmentRepository.is_lesson_in_enrollment(db, enrollment_id, lesson_id)
        if not lesson_found:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found in this course.")
            
        prog = await LessonProgressRepository.get_by_enrollment_and_lesson(db, enrollment_id, lesson_id)
        
        if prog:
            if prog.status == LessonProgressStatusEnum.COMPLETED:
                await ProgressService._sync_enrollment_completion(db, enrollment_id, student_id)
                return ProgressUpdateResponse(message="Lesson already completed.", status=prog.status)
                
            prog.status = LessonProgressStatusEnum.COMPLETED
            prog.completed_at = datetime.now(timezone.utc)
            prog.updated_by = student_id
            await LessonProgressRepository.update(db, prog)
            await ProgressService._sync_enrollment_completion(db, enrollment_id, student_id)
            return ProgressUpdateResponse(message="Lesson marked as completed.", status=prog.status)
        else:
            prog = LessonProgress(
                enrollment_id=enrollment_id,
                lesson_id=lesson_id,
                status=LessonProgressStatusEnum.COMPLETED,
                completed_at=datetime.now(timezone.utc),
                created_by=student_id,
            )
            await LessonProgressRepository.create(db, prog)
            await ProgressService._sync_enrollment_completion(db, enrollment_id, student_id)
            return ProgressUpdateResponse(message="Lesson marked as completed.", status=prog.status)

    @staticmethod
    async def mark_incomplete(db: AsyncSession, enrollment_id: UUID, lesson_id: UUID, user_id: UUID) -> ProgressUpdateResponse:
        enrollment, student_id = await ProgressService._verify_enrollment(db, enrollment_id, user_id)
        
        lesson_found = await EnrollmentRepository.is_lesson_in_enrollment(db, enrollment_id, lesson_id)
        if not lesson_found:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found in this course.")
            
        prog = await LessonProgressRepository.get_by_enrollment_and_lesson(db, enrollment_id, lesson_id)
        
        if not prog:
            return ProgressUpdateResponse(message="Lesson already incomplete.", status=LessonProgressStatusEnum.NOT_STARTED)
            
        if prog.status != LessonProgressStatusEnum.COMPLETED:
            return ProgressUpdateResponse(message="Lesson already incomplete.", status=prog.status)
            
        prog.status = LessonProgressStatusEnum.NOT_STARTED
        prog.completed_at = None
        prog.updated_by = student_id
        await LessonProgressRepository.update(db, prog)
        await ProgressService._sync_enrollment_completion(db, enrollment_id, student_id)
        
        return ProgressUpdateResponse(message="Lesson marked as incomplete.", status=prog.status)

    @staticmethod
    def _progress_map(enrollment):
        progress_map = {}
        for progress in enrollment.lesson_progress:
            if getattr(progress, "is_deleted", False):
                continue
            if progress.lesson_id not in progress_map:
                progress_map[progress.lesson_id] = progress
                continue

            existing = progress_map[progress.lesson_id]
            progress_time = getattr(progress, "updated_at", None) or getattr(progress, "created_at", None)
            existing_time = getattr(existing, "updated_at", None) or getattr(existing, "created_at", None)
            if progress_time and existing_time and progress_time > existing_time:
                progress_map[progress.lesson_id] = progress
        return progress_map

    @staticmethod
    async def _sync_enrollment_completion(db: AsyncSession, enrollment_id: UUID, student_id: UUID) -> None:
        enrollment = await EnrollmentRepository.get_enrollment_by_id(db, enrollment_id, student_id)
        if not enrollment:
            return

        active_lessons = EnrollmentRepository.extract_active_lessons(enrollment)
        total_lessons = len(active_lessons)
        progress_map = ProgressService._progress_map(enrollment)
        completed_lessons = sum(
            1
            for lesson in active_lessons
            if progress_map.get(lesson.lesson_id)
            and progress_map[lesson.lesson_id].status == LessonProgressStatusEnum.COMPLETED
        )
        progress_percentage = (completed_lessons / total_lessons * 100) if total_lessons else 0.0
        completed_at = datetime.now(timezone.utc) if total_lessons and progress_percentage >= 100 else None

        await EnrollmentRepository.update_completion(
            db,
            enrollment,
            round(progress_percentage, 2),
            completed_at,
            student_id,
        )
