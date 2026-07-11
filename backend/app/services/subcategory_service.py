from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import SubCategoryStatusEnum
from app.models.subcategory import SubCategory
from app.repositories.category_repository import CategoryRepository
from app.repositories.subcategory_repository import SubCategoryRepository
from app.schemas.category import (
    SubCategoryCreateRequest,
    SubCategoryListResponse,
    SubCategoryResponse,
    SubCategoryStatusUpdateRequest,
    SubCategoryUpdateRequest,
)
from app.schemas.common.pagination import PaginationMeta
from app.utils.pagination import paginate


class SubCategoryService:
    """Service class for sub-category business logic."""

    @staticmethod
    async def get_subcategories(db: AsyncSession, page: int, limit: int, status: SubCategoryStatusEnum | None = None, search: str | None = None, category_id: UUID | None = None) -> SubCategoryListResponse:
        """
        Return a paginated list of sub-categories filtered by optional status, search, and category.
        Provides sub-category items and pagination metadata for the requested page and limit.
        """
        # Calculate the offset for pagination based on page and limit.
        offset = (page - 1) * limit

        # Fetch sub-categories matching the filter criteria.
        subcategories = await SubCategoryRepository.get_all(
            db=db,
            offset=offset,
            limit=limit,
            status=status,
            search=search,
            category_id=category_id,
        )

        # Get total count for pagination metadata.
        total_records = await SubCategoryRepository.count_subcategories(
            db=db,
            status=status,
            search=search,
            category_id=category_id,
        )

        pagination_data = paginate(
            page=page,
            limit=limit,
            total_records=total_records,
        )

        return SubCategoryListResponse(
            items=[
                SubCategoryResponse.model_validate(subcategory)
                for subcategory in subcategories
            ],
            pagination=PaginationMeta(**pagination_data),
        )

    @staticmethod
    async def get_subcategory(db: AsyncSession, subcategory_id: UUID) -> SubCategoryResponse:
        """
        Fetch a sub-category by its unique identifier.
        Raises HTTPException with 404 if the sub-category does not exist.
        """
        subcategory = await SubCategoryRepository.get_by_id(
            db=db,
            sub_category_id=subcategory_id,
        )

        if not subcategory:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sub-category not found.",
            )

        return SubCategoryResponse.model_validate(subcategory)

    @staticmethod
    async def create_subcategory(db: AsyncSession, payload: SubCategoryCreateRequest, created_by: UUID) -> SubCategoryResponse:
        """
        Create a new sub-category or restore a previously deleted one.
        Raises HTTPException with 400 if a sub-category with the same name already exists in the category.
        """
        # Ensure the referenced category exists before creating the sub-category.
        await SubCategoryService._ensure_category_exists(
            db=db,
            category_id=payload.category_id,
        )

        subcategory_name = payload.sub_category_name.strip()
        existing_subcategory = await SubCategoryRepository.get_by_name(
            db=db,
            category_id=payload.category_id,
            sub_category_name=subcategory_name,
        )

        if existing_subcategory:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Sub-category already exists in this category.",
            )

        deleted_subcategory = await SubCategoryRepository.get_deleted_by_name(
            db=db,
            category_id=payload.category_id,
            sub_category_name=subcategory_name,
        )

        if deleted_subcategory:
            deleted_subcategory.sub_category_name = subcategory_name
            deleted_subcategory.description = payload.description
            deleted_subcategory.status = SubCategoryStatusEnum.ACTIVE
            deleted_subcategory.is_deleted = False
            deleted_subcategory.deleted_by = None
            deleted_subcategory.deleted_at = None
            deleted_subcategory.updated_by = created_by

            subcategory = await SubCategoryRepository.update(
                db=db,
                sub_category=deleted_subcategory,
            )

            return SubCategoryResponse.model_validate(subcategory)

        # Create a fresh active sub-category record.
        subcategory = SubCategory(
            category_id=payload.category_id,
            sub_category_name=subcategory_name,
            description=payload.description,
            status=SubCategoryStatusEnum.ACTIVE,
            created_by=created_by,
        )

        subcategory = await SubCategoryRepository.create(
            db=db,
            sub_category=subcategory,
        )

        return SubCategoryResponse.model_validate(subcategory)

    @staticmethod
    async def update_subcategory(db: AsyncSession, subcategory_id: UUID, payload: SubCategoryUpdateRequest, updated_by: UUID) -> SubCategoryResponse:
        """
        Update an existing sub-category's details.
        Raises HTTPException with 404 if the sub-category does not exist.
        Raises HTTPException with 400 if a sub-category with the new name already exists in the target category.
        """
        subcategory = await SubCategoryService._get_existing_subcategory(
            db=db,
            subcategory_id=subcategory_id,
        )

        target_category_id = payload.category_id or subcategory.category_id
        if payload.category_id is not None:
            await SubCategoryService._ensure_category_exists(
                db=db,
                category_id=payload.category_id,
            )

        target_name = (
            payload.sub_category_name.strip()
            if payload.sub_category_name is not None
            else subcategory.sub_category_name
        )

        if (target_category_id != subcategory.category_id or target_name.lower() != subcategory.sub_category_name.lower()):
            existing_subcategory = await SubCategoryRepository.get_by_name(
                db=db,
                category_id=target_category_id,
                sub_category_name=target_name,
            )

            if (
                existing_subcategory
                and existing_subcategory.sub_category_id != subcategory.sub_category_id
            ):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Sub-category already exists in this category.",
                )

        subcategory.category_id = target_category_id
        subcategory.sub_category_name = target_name

        if payload.description is not None:
            subcategory.description = payload.description.strip()

        subcategory.updated_by = updated_by

        subcategory = await SubCategoryRepository.update(
            db=db,
            sub_category=subcategory,
        )

        return SubCategoryResponse.model_validate(subcategory)

    @staticmethod
    async def update_subcategory_status(db: AsyncSession, subcategory_id: UUID, payload: SubCategoryStatusUpdateRequest, updated_by: UUID) -> SubCategoryResponse:
        """
        Update the status of a sub-category.
        Raises HTTPException with 404 if the sub-category does not exist.
        """
        subcategory = await SubCategoryService._get_existing_subcategory(
            db=db,
            subcategory_id=subcategory_id,
        )

        subcategory.status = payload.status
        subcategory.updated_by = updated_by

        subcategory = await SubCategoryRepository.update(
            db=db,
            sub_category=subcategory,
        )

        return SubCategoryResponse.model_validate(subcategory)

    @staticmethod
    async def delete_subcategory(db: AsyncSession, subcategory_id: UUID, deleted_by: UUID) -> dict[str, str]:
        """
        Soft delete a sub-category.
        Raises HTTPException with 404 if the sub-category does not exist.
        Raises HTTPException with 400 if the sub-category has associated courses.
        """
        subcategory = await SubCategoryService._get_existing_subcategory(
            db=db,
            subcategory_id=subcategory_id,
        )

        has_courses = await SubCategoryRepository.has_courses(
            db=db,
            sub_category_id=subcategory_id,
        )

        if has_courses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete sub-category with courses.",
            )

        # Soft delete the sub-category and persist deletion metadata.
        subcategory.is_deleted = True
        subcategory.deleted_by = deleted_by
        subcategory.deleted_at = datetime.now(timezone.utc)

        await SubCategoryRepository.soft_delete(
            db=db,
            sub_category=subcategory,
        )

        return {
            "message": "Sub-category deleted successfully."
        }

    @staticmethod
    async def _ensure_category_exists(db: AsyncSession, category_id: UUID) -> None:
        """
        Verify that the referenced category exists.
        Raises HTTPException with 404 if the category does not exist.
        """
        category = await CategoryRepository.get_by_id(
            db=db,
            category_id=category_id,
        )

        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found.",
            )

    @staticmethod
    async def _get_existing_subcategory(db: AsyncSession, subcategory_id: UUID) -> SubCategory:
        """
        Fetch an existing sub-category and raise if not found.
        """
        subcategory = await SubCategoryRepository.get_by_id(
            db=db,
            sub_category_id=subcategory_id,
        )

        if not subcategory:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sub-category not found.",
            )

        return subcategory
