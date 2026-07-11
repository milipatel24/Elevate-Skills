from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.dependencies import require_roles
from app.models.user import User
from app.schemas.instructor.instructor_profile_schema import (
    InstructorProfileResponse,
    InstructorProfileUpdate,
    InstructorStatsResponse,
)
from app.services.instructor_profile_service import (
    InstructorProfileService,
)
from app.models.enums import SignupRoleEnum
from app.api.v1.instructor_helpers import get_instructor_profile_id

router = APIRouter(prefix="/instructor", tags=["Instructor"])

@router.get("/stats", response_model=InstructorStatsResponse)
async def get_instructor_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            SignupRoleEnum.INSTRUCTOR.value
        )
    ),
):
    """
    Retrieve statistics for the authenticated instructor's dashboard.
    """
    instructor_id = await get_instructor_profile_id(
        db=db,
        user_id=current_user.user_id,
    )
    return await InstructorProfileService.get_instructor_stats(
        db,
        instructor_id,
    )

@router.get("/profile", response_model=InstructorProfileResponse)
async def get_instructor_profile(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            SignupRoleEnum.INSTRUCTOR.value
        )
    ),
):
    
    """
    Retrieve the profile details of the authenticated instructor.
    Requires a valid instructor account.
    """

    profile = await InstructorProfileService.get_profile(
        db,
        current_user,
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Instructor profile not found",
        )

    return profile

@router.patch("/profile", response_model=InstructorProfileResponse)
async def update_instructor_profile(
    profile_data: InstructorProfileUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            SignupRoleEnum.INSTRUCTOR.value
        )
    ),
):
    """
    Update the profile information of the authenticated instructor.
    Requires a valid instructor account.
    """

    try:
        return await InstructorProfileService.update_profile(
            db,
            current_user,
            profile_data,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e),
        )