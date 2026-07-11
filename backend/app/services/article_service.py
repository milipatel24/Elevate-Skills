from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.lesson_article import LessonArticle
from app.repositories.lesson_repository import LessonRepository
from app.repositories.article_repository import ArticleRepository
from app.repositories.section_repository import SectionRepository
from app.repositories.course_repository import CourseRepository
from app.repositories.enrollment_repository import EnrollmentRepository
from app.schemas.lesson.article import (
    ArticleCreateRequest,
    ArticleResponse,
    ArticleUpdateRequest,
)


class ArticleService:
    """
    Service for handling operations related to lesson articles.
    Manages article creation, updates (via versioning), retrieval, and deletion.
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
    async def create_article(db: AsyncSession, lesson_id: UUID, payload: ArticleCreateRequest, instructor_id: UUID) -> ArticleResponse:
        """
        Create a new article for a lesson.
        Enforces mutual exclusivity, ensuring a lesson cannot have both a video and an article.
        """
        lesson = await ArticleService._verify_ownership(db=db, lesson_id=lesson_id, instructor_id=instructor_id, for_update=True)
        
        # Ensure a lesson does not already have active video content
        has_active_video = any(not v.is_deleted for v in lesson.lesson_videos) if lesson.lesson_videos else False
        if has_active_video:
            raise HTTPException(status_code=400, detail="Lesson already contains a video.")
            
        has_active_article = any(not a.is_deleted for a in lesson.lesson_articles) if lesson.lesson_articles else False
        if has_active_article:
            raise HTTPException(status_code=400, detail="Lesson already contains an article.")
            
        article = LessonArticle(
            lesson_id=lesson_id,
            content=payload.content,
            created_by=instructor_id,
        )

        article = await ArticleRepository.create(db=db, article=article)

        return ArticleResponse.model_validate(article)

    @staticmethod
    async def update_article(db: AsyncSession, lesson_id: UUID, payload: ArticleUpdateRequest, instructor_id: UUID) -> ArticleResponse:
        """
        Update an article using a soft-delete and replace approach (append-only history).
        The old article is marked as deleted, and a new record is created with the updated values.
        """
        await ArticleService._verify_ownership(db=db, lesson_id=lesson_id, instructor_id=instructor_id)
        
        old_article = await ArticleRepository.get_by_lesson_id(db=db, lesson_id=lesson_id)
        if not old_article:
            raise HTTPException(status_code=404, detail="Article not found.")
            
        # Mark the existing record as soft-deleted to maintain a history of changes
        old_article.is_deleted = True
        old_article.deleted_at = datetime.now(timezone.utc)
        old_article.deleted_by = instructor_id
        await ArticleRepository.soft_delete(db=db, article=old_article)
        
        # Create a new record containing the updated fields or falling back to the old fields
        new_article = LessonArticle(
            lesson_id=lesson_id,
            content=payload.content if payload.content is not None else old_article.content,
            created_by=instructor_id,
        )

        new_article = await ArticleRepository.create(db=db, article=new_article)

        return ArticleResponse.model_validate(new_article)

    @staticmethod
    async def get_article(db: AsyncSession, lesson_id: UUID, user_id: UUID) -> ArticleResponse:
        """
        Retrieve the article for a given lesson.
        Enforces enrollment checks unless the lesson is marked as a preview.
        """
        lesson = await LessonRepository.get_by_id(db=db, lesson_id=lesson_id)
        if not lesson:
            raise HTTPException(status_code=404, detail="Lesson not found.")
            
        article = await ArticleRepository.get_by_lesson_id(db=db, lesson_id=lesson_id)
        if not article:
            raise HTTPException(status_code=404, detail="Article not found.")
            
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
                
        return ArticleResponse.model_validate(article)

    @staticmethod
    async def delete_article(db: AsyncSession, lesson_id: UUID, instructor_id: UUID) -> dict[str, str]:
        """
        Soft delete the article associated with the given lesson.
        """
        await ArticleService._verify_ownership(db=db, lesson_id=lesson_id, instructor_id=instructor_id)
        
        article = await ArticleRepository.get_by_lesson_id(db=db, lesson_id=lesson_id)
        if not article:
            raise HTTPException(status_code=404, detail="Article not found.")
            
        article.is_deleted = True
        article.deleted_at = datetime.now(timezone.utc)
        article.deleted_by = instructor_id

        await ArticleRepository.soft_delete(db=db, article=article)

        return {"message": "Article deleted successfully."}
