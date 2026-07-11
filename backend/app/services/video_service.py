from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.lesson_video import LessonVideo
from app.repositories.lesson_repository import LessonRepository
from app.repositories.video_repository import VideoRepository
from app.repositories.section_repository import SectionRepository
from app.repositories.course_repository import CourseRepository
from app.repositories.enrollment_repository import EnrollmentRepository
from app.schemas.lesson.video import (
    VideoResponse,
    VideoUpdateRequest,
)
from app.services.storage_service import save_video_file


class VideoService:
    """
    Service for handling operations related to lesson videos.
    Manages video creation, updates (via versioning), retrieval, and deletion.
    """

    @staticmethod
    async def _verify_ownership(db: AsyncSession, lesson_id: UUID, instructor_id: UUID, for_update: bool = False):
        """
        Verify that the requesting instructor owns the course containing this lesson.
        Optionally locks the lesson row if for_update=True.
        """
        if for_update:
            lesson = await LessonRepository.get_by_id_for_update(db=db, lesson_id=lesson_id)
        else:
            lesson = await LessonRepository.get_by_id(db=db, lesson_id=lesson_id)
            
        if not lesson:
            raise HTTPException(status_code=404, detail="Lesson not found.")
            
        section = await SectionRepository.get_by_id(db=db, section_id=lesson.section_id)
        if not section:
            raise HTTPException(status_code=404, detail="Section not found.")
            
        course = await CourseRepository.get_by_id(db=db, course_id=section.course_id)
        if not course:
            raise HTTPException(status_code=404, detail="Course not found.")
            
        if course.instructor_id != instructor_id:
            raise HTTPException(status_code=403, detail="Access denied.")
            
        return lesson

    @staticmethod
    async def create_video(
        db: AsyncSession,
        lesson_id: UUID,
        video_file: UploadFile,
        instructor_id: UUID,
        video_source: str | None = None,
        thumbnail_url: str | None = None,
        duration_seconds: int | None = None,
        processing_status: str = "pending",
    ) -> VideoResponse:
        """
        Upload and create a new video for a lesson.
        Enforces mutual exclusivity, ensuring a lesson cannot have both a video and an article.
        """
        lesson = await VideoService._verify_ownership(db=db, lesson_id=lesson_id, instructor_id=instructor_id, for_update=True)
        
        # Ensure a lesson does not already have active article content
        has_active_article = any(not a.is_deleted for a in lesson.lesson_articles) if lesson.lesson_articles else False
        if has_active_article:
            raise HTTPException(status_code=400, detail="Lesson already contains an article.")
            
        has_active_video = any(not v.is_deleted for v in lesson.lesson_videos) if lesson.lesson_videos else False
        if has_active_video:
            raise HTTPException(status_code=400, detail="Lesson already contains a video.")
            
        video_url, file_size_bytes = await save_video_file(video_file=video_file, lesson_id=lesson_id)
        file_size_mb = file_size_bytes // (1024 * 1024)

        video = LessonVideo(
            lesson_id=lesson_id,
            video_source=video_source,
            video_url=video_url,
            sort_order=1,
            file_size_mb=file_size_mb,
            thumbnail_url=thumbnail_url,
            duration_seconds=duration_seconds,
            processing_status=processing_status,
            created_by=instructor_id,
        )

        video = await VideoRepository.create(db=db, video=video)

        return VideoResponse.model_validate(video)

    @staticmethod
    async def update_video(db: AsyncSession, lesson_id: UUID, payload: VideoUpdateRequest, instructor_id: UUID) -> VideoResponse:
        """
        Update a video using a soft-delete and replace approach (append-only history).
        The old video is marked as deleted, and a new record is created with the updated values.
        """
        await VideoService._verify_ownership(db=db, lesson_id=lesson_id, instructor_id=instructor_id)
        
        old_video = await VideoRepository.get_by_lesson_id(db=db, lesson_id=lesson_id)
        if not old_video:
            raise HTTPException(status_code=404, detail="Video not found.")
            
        # Mark the existing record as soft-deleted to maintain a history of changes
        old_video.is_deleted = True
        old_video.deleted_at = datetime.now(timezone.utc)
        old_video.deleted_by = instructor_id
        await VideoRepository.soft_delete(db=db, video=old_video)
        
        # Create a new record containing the updated fields or falling back to the old fields
        new_video = LessonVideo(
            lesson_id=lesson_id,
            video_source=payload.video_source if payload.video_source is not None else old_video.video_source,
            video_url=payload.video_url if payload.video_url is not None else old_video.video_url,
            sort_order=old_video.sort_order,
            file_size_mb=payload.file_size_mb if payload.file_size_mb is not None else old_video.file_size_mb,
            thumbnail_url=payload.thumbnail_url if payload.thumbnail_url is not None else old_video.thumbnail_url,
            duration_seconds=payload.duration_seconds if payload.duration_seconds is not None else old_video.duration_seconds,
            processing_status=payload.processing_status if payload.processing_status is not None else old_video.processing_status,
            created_by=instructor_id,
        )

        new_video = await VideoRepository.create(db=db, video=new_video)

        return VideoResponse.model_validate(new_video)

    @staticmethod
    async def delete_video(db: AsyncSession, lesson_id: UUID, instructor_id: UUID) -> dict[str, str]:
        """
        Soft delete the video associated with the given lesson.
        """
        await VideoService._verify_ownership(db=db, lesson_id=lesson_id, instructor_id=instructor_id)
        
        video = await VideoRepository.get_by_lesson_id(db=db, lesson_id=lesson_id)
        if not video:
            raise HTTPException(status_code=404, detail="Video not found.")
            
        video.is_deleted = True
        video.deleted_at = datetime.now(timezone.utc)
        video.deleted_by = instructor_id

        await VideoRepository.soft_delete(db=db, video=video)

        return {"message": "Video deleted successfully."}

    @staticmethod
    async def get_video(db: AsyncSession, lesson_id: UUID, user_id: UUID) -> VideoResponse:
        """
        Retrieve the video for a given lesson.
        Enforces enrollment checks unless the lesson is marked as a preview.
        """
        lesson = await LessonRepository.get_by_id(db=db, lesson_id=lesson_id)
        if not lesson:
            raise HTTPException(status_code=404, detail="Lesson not found.")
            
        video = await VideoRepository.get_by_lesson_id(db=db, lesson_id=lesson_id)
        if not video:
            raise HTTPException(status_code=404, detail="Video not found.")
            
        if not lesson.is_preview:
            student_profile_id = await EnrollmentRepository.get_student_profile_id(db=db, user_id=user_id)
            if not student_profile_id:
                raise HTTPException(status_code=403, detail="Access denied. You must be enrolled to view this lesson.")
                
            section = await SectionRepository.get_by_id(db=db, section_id=lesson.section_id)
            if not section:
                raise HTTPException(status_code=404, detail="Section not found.")
                
            is_enrolled = await EnrollmentRepository.get_enrollment_by_course(
                db=db, student_id=student_profile_id, course_id=section.course_id
            )
            if not is_enrolled:
                raise HTTPException(status_code=403, detail="Access denied. You must be enrolled to view this lesson.")
                
        return VideoResponse.model_validate(video)
