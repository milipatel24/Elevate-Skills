from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.dependencies import require_roles
from app.models.user import User
from app.schemas.student.student_profile_schema import (
    StudentProfileResponse,
    StudentProfileUpdate,
)
from app.services.student_profile_service import (
    StudentProfileService,
)
from app.models.enums import SignupRoleEnum

router = APIRouter(
    prefix="/student",
    tags=["Student"]
)

@router.get("/profile", response_model=StudentProfileResponse)
async def get_student_profile(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(SignupRoleEnum.STUDENT.value)
    )
):
    """
    Retrieve the profile details of the authenticated student.
    Requires a valid student account.
    """

    profile = await StudentProfileService.get_profile(
        db,
        current_user
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Student profile not found"
        )

    return profile

    
@router.patch("/profile", response_model=StudentProfileResponse)
async def update_student_profile(
    profile_data: StudentProfileUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(SignupRoleEnum.STUDENT.value)
    )
):
    """
    Update the profile information of the authenticated student.
    Requires a valid student account.
    """

    try:
        return await StudentProfileService.update_profile(
            db,
            current_user,
            profile_data
        )

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )