from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.dependencies import require_roles
from app.models.enums import CategoryStatusEnum, RoleNameEnum
from app.models.user import User
from app.schemas.auth.token_schema import MessageResponse
from app.schemas.category import (
    CategoryCreateRequest,
    CategoryListResponse,
    CategoryResponse,
    CategoryStatusUpdateRequest,
    CategoryUpdateRequest,
)
from app.services.category_service import CategoryService

router = APIRouter(
    prefix="/categories",
    tags=["Categories"],
)

@router.get("", response_model=CategoryListResponse, status_code=status.HTTP_200_OK)
async def get_categories(
    page: int = Query(default=1, ge=1), 
    limit: int = Query(default=10, ge=1, le=100), 
    status_filter: CategoryStatusEnum | None = Query(default=None), 
    search: str | None = Query(default=None), 
    db: AsyncSession = Depends(get_db)
):
    """
    Get a paginated list of categories.
    """

    return await CategoryService.get_categories(
        db=db,
        page=page,
        limit=limit,
        status=status_filter,
        search=search,
    )

@router.get("/{category_id}", response_model=CategoryResponse, status_code=status.HTTP_200_OK)
async def get_category(
    category_id: UUID, 
    db: AsyncSession = Depends(get_db)
):
    """
    Get category details by ID.
    """

    return await CategoryService.get_category(
        db=db,
        category_id=category_id,
    )


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED,)
async def create_category(
    payload: CategoryCreateRequest,
    current_user: User = Depends(
        require_roles(RoleNameEnum.ADMIN.value)
    ),
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new category.
    Requires admin access.
    """

    return await CategoryService.create_category(
        db=db,
        payload=payload,
        created_by=current_user.user_id,
    )


@router.put("/{category_id}", response_model=CategoryResponse, status_code=status.HTTP_200_OK)
async def update_category(
    category_id: UUID,
    payload: CategoryUpdateRequest,
    current_user: User = Depends(
        require_roles(RoleNameEnum.ADMIN.value)
    ),
    db: AsyncSession = Depends(get_db),
):
    """
    Update an existing category.
    Requires admin access.
    """

    return await CategoryService.update_category(
        db=db,
        category_id=category_id,
        payload=payload,
        updated_by=current_user.user_id,
    )


@router.patch("/{category_id}/status", response_model=CategoryResponse, status_code=status.HTTP_200_OK)
async def update_category_status(
    category_id: UUID,
    payload: CategoryStatusUpdateRequest,
    current_user: User = Depends(
        require_roles(RoleNameEnum.ADMIN.value)
    ),
    db: AsyncSession = Depends(get_db),
):
    """
    Update the status of a category.
    Requires admin access.
    """

    return await CategoryService.update_category_status(
        db=db,
        category_id=category_id,
        payload=payload,
        updated_by=current_user.user_id,
    )


@router.delete("/{category_id}", response_model=MessageResponse, status_code=status.HTTP_200_OK)
async def delete_category(
    category_id: UUID,
    current_user: User = Depends(
        require_roles(RoleNameEnum.ADMIN.value)
    ),
    db: AsyncSession = Depends(get_db),
):
    """
    Soft delete a category.
    Requires admin access.
    """

    return await CategoryService.delete_category(
        db=db,
        category_id=category_id,
        deleted_by=current_user.user_id,
    )
