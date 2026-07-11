from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies import get_db, require_roles, get_current_user
from app.models.user import User
from app.models.role import RoleNameEnum
from app.schemas.lesson.lesson import (
    LessonCreateRequest,
    LessonResponse,
    LessonUpdateRequest,
    LessonReorderRequest,
    MessageResponse
)
from app.services.lesson_service import LessonService


router = APIRouter(
    prefix="/courses/{course_id}/sections/{section_id}/lessons",
    tags=["Instructor Lessons"],
)


@router.post("", response_model=LessonResponse, status_code=status.HTTP_201_CREATED)
async def create_lesson(
    course_id: UUID,
    section_id: UUID,
    payload: LessonCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR)),
):
    """
    Create a new lesson within a specific course section.
    Only the owner instructor can create lessons.
    """
    return await LessonService.create_lesson(
        db=db,
        course_id=course_id,
        section_id=section_id,
        payload=payload,
        instructor_id=current_user.instructor_profile.instructor_profile_id,
    )


@router.get("", response_model=list[LessonResponse])
async def get_lessons(
    course_id: UUID,
    section_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR)),
):
    """
    Get all lessons for a specific course section.
    Only the owner instructor can view this list.
    """
    return await LessonService.get_lessons(
        db=db,
        course_id=course_id,
        section_id=section_id,
        instructor_id=current_user.instructor_profile.instructor_profile_id,
    )


@router.put("/{lesson_id}", response_model=LessonResponse)
async def update_lesson(
    course_id: UUID,
    section_id: UUID,
    lesson_id: UUID,
    payload: LessonUpdateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR)),
):
    """
    Update an existing lesson's details.
    Only the owner instructor can update.
    """
    return await LessonService.update_lesson(
        db=db,
        course_id=course_id,
        section_id=section_id,
        lesson_id=lesson_id,
        payload=payload,
        instructor_id=current_user.instructor_profile.instructor_profile_id,
    )


@router.delete("/{lesson_id}", response_model=MessageResponse, status_code=status.HTTP_200_OK)
async def delete_lesson(
    course_id: UUID,
    section_id: UUID,
    lesson_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR)),
):
    """
    Delete a lesson.
    Only the owner instructor can delete.
    """
    return await LessonService.delete_lesson(
        db=db,
        course_id=course_id,
        section_id=section_id,
        lesson_id=lesson_id,
        instructor_id=current_user.instructor_profile.instructor_profile_id,
    )


@router.patch("/reorder", response_model=MessageResponse, status_code=status.HTTP_200_OK)
async def reorder_lessons(
    course_id: UUID,
    section_id: UUID,
    payload: LessonReorderRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR)),
):
    """
    Reorder lessons within a section.
    Only the owner instructor can reorder lessons.
    """
    return await LessonService.reorder_lessons(
        db=db,
        course_id=course_id,
        section_id=section_id,
        payload=payload,
        instructor_id=current_user.instructor_profile.instructor_profile_id,
    )


learner_router = APIRouter(
    prefix="/learner/courses/{course_id}/sections/{section_id}/lessons",
    tags=["Learner Lessons"],
)


@learner_router.get("", response_model=list[LessonResponse])
async def get_lessons_for_learner(
    course_id: UUID,
    section_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all lessons in a section for enrolled students or authenticated users."""
    return await LessonService.get_lessons(
        db=db,
        course_id=course_id,
        section_id=section_id,
    )
