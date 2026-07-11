from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies import get_db, require_roles
from app.models.user import User
from app.schemas.section.section import (
    SectionCreateRequest,
    SectionResponse,   
    SectionUpdateRequest,
    MessageResponse
)
from app.services.section_service import SectionService
from app.models.role import RoleNameEnum


router = APIRouter(
    prefix="/courses/{course_id}/sections",
    tags=["Instructor Sections"],
)


@router.post("", response_model=SectionResponse, status_code=status.HTTP_201_CREATED)
async def create_section(
    course_id: UUID,
    payload: SectionCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(RoleNameEnum.INSTRUCTOR)
    ),
):
    return await SectionService.create_section(
        db=db,
        course_id=course_id,
        payload=payload,
        instructor_id=current_user.instructor_profile.instructor_profile_id,
    )


@router.get("", response_model=list[SectionResponse])
async def get_sections(
    course_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(RoleNameEnum.INSTRUCTOR)
    ),
):
    return await SectionService.get_sections(
        db=db,
        course_id=course_id,
        instructor_id=current_user.instructor_profile.instructor_profile_id,
    )


@router.put("/{section_id}", response_model=SectionResponse)
async def update_section(
    section_id: UUID,
    payload: SectionUpdateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(RoleNameEnum.INSTRUCTOR)
    ),
):
    return await SectionService.update_section(
        db=db,
        section_id=section_id,
        payload=payload,
        instructor_id=current_user.instructor_profile.instructor_profile_id,
    )


@router.delete("/{section_id}", response_model=MessageResponse, status_code=status.HTTP_200_OK)
async def delete_section(
    section_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(RoleNameEnum.INSTRUCTOR)
    ),
):
    return await SectionService.delete_section(
        db=db,
        section_id=section_id,
        instructor_id=current_user.instructor_profile.instructor_profile_id,
        deleted_by=current_user.user_id,
    )