from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.lesson import Lesson
from app.repositories.course_repository import CourseRepository
from app.repositories.section_repository import SectionRepository
from app.repositories.lesson_repository import LessonRepository
from app.schemas.lesson.lesson import (
    LessonCreateRequest,
    LessonResponse,
    LessonUpdateRequest,
    LessonReorderRequest,
)


class LessonService:
    """
    Service for managing course lessons within a section.
    Handles creation, listing, updating, soft deletion, and reordering of lessons.
    """

    @staticmethod
    async def create_lesson(db: AsyncSession, course_id: UUID, section_id: UUID, payload: LessonCreateRequest, instructor_id: UUID) -> LessonResponse:
        """
        Create a new lesson for a specific section.
        """
        # Validate that the course exists and belongs to the requesting instructor

        course = await CourseRepository.get_by_id(db=db, course_id=course_id)
        if not course:
            raise HTTPException(status_code=404, detail="Course not found.")

        if course.instructor_id != instructor_id:
            raise HTTPException(status_code=403, detail="Access denied.")
            
        # Verify that the section belongs to the validated course
        section = await SectionRepository.get_by_id(db=db, section_id=section_id)
        if not section or section.course_id != course_id:
            raise HTTPException(status_code=404, detail="Section not found.")

        # Place the new lesson at the end of the section by default
        total_lessons = await LessonRepository.count_by_section(db=db, section_id=section_id)

        lesson = Lesson(
            section_id=section_id,
            title=payload.title,
            is_preview=payload.is_preview,
            sort_order=total_lessons + 1,
            created_by=instructor_id,
        )

        lesson = await LessonRepository.create(db=db, lesson=lesson)

        return LessonResponse.model_validate(lesson)

    @staticmethod
    async def get_lessons(db: AsyncSession, course_id: UUID, section_id: UUID, instructor_id: UUID | None = None) -> list[LessonResponse]:
        """
        Retrieve all non-deleted lessons for a section, ordered by their sort_order.
        Instructor-only endpoints supply `instructor_id` to enforce ownership.
        """
        
        course = await CourseRepository.get_by_id(db=db, course_id=course_id)

         # Check course and ownership (if instructor_id is provided)
        if not course:
            raise HTTPException(status_code=404, detail="Course not found.")
            
        if instructor_id and course.instructor_id != instructor_id:
            raise HTTPException(status_code=403, detail="Access denied.")
            
        section = await SectionRepository.get_by_id(db=db, section_id=section_id)
        if not section or section.course_id != course_id:
            raise HTTPException(status_code=404, detail="Section not found.")

        lessons = await LessonRepository.get_by_section_ordered(db=db, section_id=section_id)

        return [LessonResponse.model_validate(lesson) for lesson in lessons]

    @staticmethod
    async def update_lesson(db: AsyncSession, course_id: UUID, section_id: UUID, lesson_id: UUID, payload: LessonUpdateRequest, instructor_id: UUID) -> LessonResponse:
        """
        Update a lesson's metadata (e.g., title or preview status).
        """
        # Validate course ownership
        course = await CourseRepository.get_by_id(db=db, course_id=course_id)
        if not course:
            raise HTTPException(status_code=404, detail="Course not found.")

        if course.instructor_id != instructor_id:
            raise HTTPException(status_code=403, detail="Access denied.")
            
        section = await SectionRepository.get_by_id(db=db, section_id=section_id)
        if not section or section.course_id != course_id:
            raise HTTPException(status_code=404, detail="Section not found.")

        lesson = await LessonRepository.get_by_id(db=db, lesson_id=lesson_id)
        if not lesson or lesson.section_id != section_id:
            raise HTTPException(status_code=404, detail="Lesson not found.")

        if payload.title is not None:
            lesson.title = payload.title

        if payload.is_preview is not None:
            lesson.is_preview = payload.is_preview

        lesson.updated_by = instructor_id

        lesson = await LessonRepository.update(db=db, lesson=lesson)

        return LessonResponse.model_validate(lesson)

    @staticmethod
    async def delete_lesson(db: AsyncSession, course_id: UUID, section_id: UUID, lesson_id: UUID, instructor_id: UUID) -> dict[str, str]:
        """
        Soft delete a lesson, keeping its history but hiding it from queries.
        """
        # Validate course ownership
        course = await CourseRepository.get_by_id(db=db, course_id=course_id)
        if not course:
            raise HTTPException(status_code=404, detail="Course not found.")

        if course.instructor_id != instructor_id:
            raise HTTPException(status_code=403, detail="Access denied.")
            
        section = await SectionRepository.get_by_id(db=db, section_id=section_id)
        if not section or section.course_id != course_id:
            raise HTTPException(status_code=404, detail="Section not found.")

        lesson = await LessonRepository.get_by_id(db=db, lesson_id=lesson_id)
        if not lesson or lesson.section_id != section_id:
            raise HTTPException(status_code=404, detail="Lesson not found.")

        # Apply soft-delete flag instead of removing the row from the database
        lesson.is_deleted = True
        lesson.deleted_at = datetime.now(timezone.utc)
        lesson.deleted_by = instructor_id

        await LessonRepository.soft_delete(db=db, lesson=lesson)

        return {"message": "Lesson deleted successfully."}

    @staticmethod
    async def reorder_lessons(db: AsyncSession, course_id: UUID, section_id: UUID, payload: LessonReorderRequest, instructor_id: UUID) -> dict[str, str]:
        """
        Reorder multiple lessons within a section in a single batch operation.
        """
        
        course = await CourseRepository.get_by_id(db=db, course_id=course_id)
        
        # Validate course ownership
        if not course:
            raise HTTPException(status_code=404, detail="Course not found.")

        if course.instructor_id != instructor_id:
            raise HTTPException(status_code=403, detail="Access denied.")
            
        section = await SectionRepository.get_by_id(db=db, section_id=section_id)
        if not section or section.course_id != course_id:
            raise HTTPException(status_code=404, detail="Section not found.")
            
        existing_lessons = await LessonRepository.get_by_section(db=db, section_id=section_id)
        existing_lesson_ids = {lesson.lesson_id for lesson in existing_lessons}
        
        lesson_orders = {}
        sort_orders = set()
        
        for item in payload.lessons:
            if item.lesson_id not in existing_lesson_ids:
                raise HTTPException(status_code=400, detail=f"Lesson {item.lesson_id} does not belong to this section.")
            
            # Since it's a partial list, there might be temporary duplicates during reordering
            # so we only apply the requested changes
            lesson_orders[item.lesson_id] = item.sort_order

        await LessonRepository.reorder(db=db, section_id=section_id, lesson_orders=lesson_orders)

        return {"message": "Lessons reordered successfully."}
