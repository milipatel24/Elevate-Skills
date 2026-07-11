from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.dependencies import require_roles
from app.models.enums import RoleNameEnum, SubCategoryStatusEnum
from app.models.user import User
from app.schemas.auth.token_schema import MessageResponse
from app.schemas.category import (
    SubCategoryCreateRequest,
    SubCategoryListResponse,
    SubCategoryResponse,
    SubCategoryStatusUpdateRequest,
    SubCategoryUpdateRequest,
)
from app.services.subcategory_service import SubCategoryService

router = APIRouter(
    prefix="/subcategories",
    tags=["SubCategories"],
)


@router.get("", response_model=SubCategoryListResponse, status_code=status.HTTP_200_OK)
async def get_subcategories(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    status_filter: SubCategoryStatusEnum | None = Query(default=None),
    search: str | None = Query(default=None),
    category_id: UUID | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    """
    Get a paginated list of sub-categories.
    """

    return await SubCategoryService.get_subcategories(
        db=db,
        page=page,
        limit=limit,
        status=status_filter,
        search=search,
        category_id=category_id,
    )


@router.get("/{subcategory_id}", response_model=SubCategoryResponse, status_code=status.HTTP_200_OK)
async def get_subcategory(
    subcategory_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Get sub-category details by ID.
    """

    return await SubCategoryService.get_subcategory(
        db=db,
        subcategory_id=subcategory_id,
    )


@router.post("", response_model=SubCategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_subcategory(
    payload: SubCategoryCreateRequest,
    current_user: User = Depends(
        require_roles(RoleNameEnum.ADMIN.value)
    ),
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new sub-category.
    Requires admin access.
    """

    return await SubCategoryService.create_subcategory(
        db=db,
        payload=payload,
        created_by=current_user.user_id,
    )


@router.put("/{subcategory_id}", response_model=SubCategoryResponse, status_code=status.HTTP_200_OK)
async def update_subcategory(
    subcategory_id: UUID,
    payload: SubCategoryUpdateRequest,
    current_user: User = Depends(
        require_roles(RoleNameEnum.ADMIN.value)
    ),
    db: AsyncSession = Depends(get_db),
):
    """
    Update an existing sub-category.
    Requires admin access.
    """

    return await SubCategoryService.update_subcategory(
        db=db,
        subcategory_id=subcategory_id,
        payload=payload,
        updated_by=current_user.user_id,
    )


@router.patch("/{subcategory_id}/status", response_model=SubCategoryResponse, status_code=status.HTTP_200_OK)
async def update_subcategory_status(
    subcategory_id: UUID,
    payload: SubCategoryStatusUpdateRequest,
    current_user: User = Depends(
        require_roles(RoleNameEnum.ADMIN.value)
    ),
    db: AsyncSession = Depends(get_db),
):
    """
    Update the status of a sub-category.
    Requires admin access.
    """
    return await SubCategoryService.update_subcategory_status(
        db=db,
        subcategory_id=subcategory_id,
        payload=payload,
        updated_by=current_user.user_id,
    )


@router.delete("/{subcategory_id}", response_model=MessageResponse, status_code=status.HTTP_200_OK)
async def delete_subcategory(
    subcategory_id: UUID,
    current_user: User = Depends(
        require_roles(RoleNameEnum.ADMIN.value)
    ),
    db: AsyncSession = Depends(get_db),
):
    """
    Soft delete a sub-category.
    Requires admin access.
    """

    return await SubCategoryService.delete_subcategory(
        db=db,
        subcategory_id=subcategory_id,
        deleted_by=current_user.user_id,
    )
