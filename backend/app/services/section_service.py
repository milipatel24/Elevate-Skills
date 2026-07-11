from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.section import Section
from app.repositories.course_repository import CourseRepository
from app.repositories.section_repository import SectionRepository
from app.schemas.section.section import (
    SectionCreateRequest,
    SectionResponse,
    SectionUpdateRequest,
)


class SectionService:

    @staticmethod
    async def create_section(db: AsyncSession, course_id: UUID, payload: SectionCreateRequest, instructor_id: UUID) -> SectionResponse:
        """Create a new section for a course."""

        course = await CourseRepository.get_by_id(
            db=db,
            course_id=course_id,
        )

        if not course:
            raise HTTPException(
                status_code=404,
                detail="Course not found.",
            )

        if course.instructor_id != instructor_id:
            raise HTTPException(
                status_code=403,
                detail="You do not have permission to access this course.",
            )

        total_sections = await SectionRepository.count_by_course(
            db=db,
            course_id=course_id,
        )

        section = Section(
            course_id=course_id,
            title=payload.title,
            description=payload.description,
            sort_order=total_sections + 1,
            created_by=instructor_id,
        )

        section = await SectionRepository.create(
            db=db,
            section=section,
        )

        return SectionResponse.model_validate(section)

    @staticmethod
    async def get_sections(db: AsyncSession, course_id: UUID, instructor_id: UUID) -> list[SectionResponse]:
        """Retrieve all sections for a course."""

        course = await CourseRepository.get_by_id(
            db=db,
            course_id=course_id,
        )

        if not course:
            raise HTTPException(
                status_code=404,
                detail="Course not found.",
            )

        if course.instructor_id != instructor_id:
            raise HTTPException(
                status_code=403,
                detail="Access denied.",
            )

        sections = await SectionRepository.get_by_course(
            db=db,
            course_id=course_id,
        )

        return [
            SectionResponse.model_validate(section)
            for section in sections
        ]

    @staticmethod
    async def update_section(db: AsyncSession, section_id: UUID, payload: SectionUpdateRequest, instructor_id: UUID) -> SectionResponse:
        """Update a section."""

        section = await SectionRepository.get_by_id(
            db=db,
            section_id=section_id,
        )

        if not section:
            raise HTTPException(
                status_code=404,
                detail="Section not found.",
            )

        course = await CourseRepository.get_by_id(
            db=db,
            course_id=section.course_id,
        )

        if course.instructor_id != instructor_id:
            raise HTTPException(
                status_code=403,
                detail="Access denied.",
            )

        if payload.title is not None:
            section.title = payload.title

        if payload.description is not None:
            section.description = payload.description

        section.updated_by = instructor_id

        section = await SectionRepository.update(
            db=db,
            section=section,
        )

        return SectionResponse.model_validate(section)

    @staticmethod
    async def delete_section(db: AsyncSession, section_id: UUID, instructor_id: UUID, deleted_by: UUID) -> dict[str, str]:
        """Soft delete a section."""

        section = await SectionRepository.get_by_id(
            db=db,
            section_id=section_id,
        )

        if not section:
            raise HTTPException(
                status_code=404,
                detail="Section not found.",
            )

        course = await CourseRepository.get_by_id(
            db=db,
            course_id=section.course_id,
        )

        if course.instructor_id != instructor_id:
            raise HTTPException(
                status_code=403,
                detail="Access denied.",
            )

        section.is_deleted = True
        section.deleted_at = datetime.now(timezone.utc)
        section.deleted_by = deleted_by

        await SectionRepository.soft_delete(
            db=db,
            section=section,
        )

        return {
            "message": "Section deleted successfully."
        }