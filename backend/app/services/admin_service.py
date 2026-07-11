from fastapi import HTTPException, status

from app.repositories.user_repository import UserRepository
from app.schemas.admin.user_list_schema import UserListResponseSchema
from app.schemas.admin.user_list_schema import UserDetailResponseSchema
from app.utils.pagination import paginate
from app.utils.response import success_response
from app.models.enums import AccountStatusEnum, RoleNameEnum
from app.models.user import User


class AdminService:
    """Handle admin-specific user management operations."""

    @staticmethod
    async def get_all_users(
        db,
        role: str | None,
        account_status: str | None,
        search: str | None,
        page: int,
        limit: int,
    ):
        """Fetch paginated users for the admin panel."""

        users, total_records = await UserRepository.get_all_users(
            db=db,
            role=role,
            account_status=account_status,
            search=search,
            page=page,
            limit=limit,
        )

        payload = success_response(
            message="Users fetched successfully",
            data={
                "users": [
                    {
                        "user_id": str(user.user_id),
                        "full_name": user.full_name,
                        "email": user.email,
                        "phone": user.phone,
                        "profile_image": user.profile_image,
                        "gender": user.gender.value if user.gender else None,
                        "date_of_birth": user.date_of_birth,
                        "account_status": user.account_status.value,
                        "role": user.role.role_name.value,
                        "created_at": user.created_at,
                        "updated_at": user.updated_at,
                    }
                    for user in users
                ],
                "pagination": paginate(
                    page=page,
                    limit=limit,
                    total_records=total_records,
                ),
            },
        )

        return UserListResponseSchema.model_validate(payload)

    @staticmethod
    async def toggle_user_status(
        db,
        user_id,
        admin_user: User,
    ):
        """Toggle a user's status for admin moderation."""

        if admin_user.user_id == user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot toggle your own status",
            )

        user = await UserRepository.get_by_id(db=db, user_id=user_id)

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        if user.role.role_name == RoleNameEnum.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin users cannot be toggled",
            )

        previous_status = user.account_status

        user = await UserRepository.toggle_status(
            db=db,
            user=user,
            updated_by=admin_user.user_id,
        )

        message = (
            "User activated successfully"
            if previous_status == AccountStatusEnum.DEACTIVATED
            else "User deactivated successfully"
        )

        return success_response(
            message=message,
            data={
                "user_id": str(user.user_id),
                "full_name": user.full_name,
                "email": user.email,
                "account_status": user.account_status.value,
            },
        )

    @staticmethod
    async def soft_delete_user(
        db,
        user_id,
        admin_user: User,
    ):
        """Soft delete a user for admin moderation."""

        if admin_user.user_id == user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot delete your own account",
            )

        user = await UserRepository.get_by_id(db=db, user_id=user_id)

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        if user.is_deleted:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User is already deleted",
            )

        if user.role.role_name == RoleNameEnum.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin users cannot be deleted",
            )

        await UserRepository.soft_delete(
            db=db,
            user=user,
            deleted_by=admin_user.user_id,
        )

        return success_response(
            message="User deleted successfully",
            data=None,
        )

    @staticmethod
    async def get_user_detail(
        db,
        user_id,
    ):
        """Fetch full user detail including role-based profile."""

        user = await UserRepository.get_user_detail(db=db, user_id=user_id)

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        profile = None

        if user.role.role_name == RoleNameEnum.STUDENT:
            profile = user.student_profile

        elif user.role.role_name == RoleNameEnum.INSTRUCTOR:
            profile = user.instructor_profile

        payload = success_response(
            message="User fetched successfully",
            data={
                "user_id": str(user.user_id),
                "full_name": user.full_name,
                "email": user.email,
                "phone": user.phone,
                "profile_image": user.profile_image,
                "gender": user.gender.value if user.gender else None,
                "date_of_birth": user.date_of_birth,
                "account_status": user.account_status.value,
                "role": user.role.role_name.value,
                "created_at": user.created_at,
                "updated_at": user.updated_at,
                "profile": (
                    {
                        "education_level": profile.education_level,
                        "learning_goal": profile.learning_goal,
                        "preferred_language": profile.preferred_language,
                        "bio": profile.bio,
                    }
                    if user.role.role_name == RoleNameEnum.STUDENT and profile
                    else (
                        {
                            "qualification": profile.qualification,
                            "expertise": profile.expertise,
                            "experience_years": profile.experience_years,
                            "bio": profile.bio,
                            "linkedin_url": profile.linkedin_url,
                        }
                        if user.role.role_name == RoleNameEnum.INSTRUCTOR and profile
                        else None
                    )
                ),
            },
        )

        return UserDetailResponseSchema.model_validate(payload)