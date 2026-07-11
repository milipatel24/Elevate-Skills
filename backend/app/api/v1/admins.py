from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.dependencies import require_roles
from app.models.enums import RoleNameEnum
from app.models.user import User
from app.schemas.admin.user_list_schema import UserDetailResponseSchema
from app.schemas.admin.user_list_schema import UserListResponseSchema
from app.services.admin_service import AdminService

from app.services.admin_course_service import AdminCourseService
from app.schemas.admin.course_schema import RejectCourseSchema, RequestChangesSchema


router = APIRouter(
	prefix="/admin",
	tags=["Admin"],
)


@router.get("/users", response_model=UserListResponseSchema)
async def get_all_users(
	role: str | None = Query(default=None),
	account_status: str | None = Query(default=None),
	search: str | None = Query(default=None),
	page: int = Query(default=1, ge=1),
	limit: int = Query(default=10, ge=1),
	db: AsyncSession = Depends(get_db),
	_admin=Depends(require_roles(RoleNameEnum.ADMIN.value)),
):
	"""Fetch paginated users for the admin panel."""

	return await AdminService.get_all_users(
		db=db,
		role=role,
		account_status=account_status,
		search=search,
		page=page,
		limit=limit,
	)


@router.get("/users/{user_id}", response_model=UserDetailResponseSchema)
async def get_user_detail(
	user_id: UUID,
	db: AsyncSession = Depends(get_db),
	_admin=Depends(require_roles(RoleNameEnum.ADMIN.value)),
):
	"""Fetch full user detail including role-based profile."""

	return await AdminService.get_user_detail(
		db=db,
		user_id=user_id,
	)


@router.patch("/users/{user_id}/toggle-status")
async def toggle_user_status(
	user_id: UUID,
	db: AsyncSession = Depends(get_db),
	admin_user: User = Depends(require_roles(RoleNameEnum.ADMIN.value)),
):
	"""Toggle a user's status for admin moderation."""

	return await AdminService.toggle_user_status(
		db=db,
		user_id=user_id,
		admin_user=admin_user,
	)


@router.delete("/users/{user_id}")
async def soft_delete_user(
	user_id: UUID,
	db: AsyncSession = Depends(get_db),
	admin_user: User = Depends(require_roles(RoleNameEnum.ADMIN.value)),
):
	"""Soft delete a user. Sets is_deleted flag instead of removing."""

	return await AdminService.soft_delete_user(
		db=db,
		user_id=user_id,
		admin_user=admin_user,
	)

@router.get("/courses")
async def get_all_courses(
    status: str | None = Query(default=None),
    instructor_id: UUID | None = Query(default=None),
    category_id: UUID | None = Query(default=None),
    search: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1),
    db: AsyncSession = Depends(get_db),
    _admin=Depends(require_roles(RoleNameEnum.ADMIN.value)),
):
    """List all courses with optional filters."""

    return await AdminCourseService.get_all_courses(
        db=db,
        status=status,
        instructor_id=instructor_id,
        category_id=category_id,
        search=search,
        page=page,
        limit=limit,
    )


@router.get("/courses/{course_id}")
async def get_course_detail(
    course_id: UUID,
    db: AsyncSession = Depends(get_db),
    _admin=Depends(require_roles(RoleNameEnum.ADMIN.value)),
):
    """Get full course detail for admin review."""

    return await AdminCourseService.get_course_detail(
        db=db,
        course_id=course_id,
    )


@router.patch("/courses/{course_id}/approve")
async def approve_course(
    course_id: UUID,
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(require_roles(RoleNameEnum.ADMIN.value)),
):
    """Approve a pending course and publish it."""

    return await AdminCourseService.approve_course(
        db=db,
        course_id=course_id,
        admin_user=admin_user,
    )


@router.patch("/courses/{course_id}/reject")
async def reject_course(
    course_id: UUID,
    body: RejectCourseSchema,
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(require_roles(RoleNameEnum.ADMIN.value)),
):
    """Reject a pending course with a reason."""

    return await AdminCourseService.reject_course(
        db=db,
        course_id=course_id,
        reason=body.reason,
        admin_user=admin_user,
    )


@router.patch("/courses/{course_id}/request-changes")
async def request_course_changes(
    course_id: UUID,
    body: RequestChangesSchema,
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(require_roles(RoleNameEnum.ADMIN.value)),
):
    """Request changes on a pending course with feedback."""

    return await AdminCourseService.request_course_changes(
        db=db,
        course_id=course_id,
        feedback=body.feedback,
        admin_user=admin_user,
    )