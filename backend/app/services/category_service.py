from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category
from app.models.enums import CategoryStatusEnum
from app.repositories.category_repository import CategoryRepository
from app.schemas.category import (
    CategoryCreateRequest,
    CategoryListResponse,
    CategoryResponse,
    CategoryStatusUpdateRequest,
    CategoryUpdateRequest,
)
from app.schemas.common.pagination import PaginationMeta
from app.utils.pagination import paginate


class CategoryService:

    @staticmethod
    async def get_categories(db: AsyncSession, page: int, limit: int, status: CategoryStatusEnum | None = None, search: str | None = None) -> CategoryListResponse:
        """
        Return a paginated list of categories filtered by optional status and search.
        Provides category items and pagination metadata for the requested page and limit.
        """
        # Calculate the offset for pagination based on page and limit.
        offset = (page - 1) * limit

        # Fetch categories matching the filter criteria.
        categories = await CategoryRepository.get_all(
            db=db,
            offset=offset,
            limit=limit,
            status=status,
            search=search,
        )

        # Get total count for pagination metadata.
        total_records = await CategoryRepository.count_categories(
            db=db,
            status=status,
            search=search,
        )

        pagination_data = paginate(
            page=page,
            limit=limit,
            total_records=total_records,
        )

        return CategoryListResponse(
            items=[
                CategoryResponse.model_validate(category)
                for category in categories
            ],
            pagination=PaginationMeta(**pagination_data),
        )

    @staticmethod
    async def get_category(db: AsyncSession, category_id: UUID) -> CategoryResponse:
        """
        Fetch a category by its unique identifier.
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

        return CategoryResponse.model_validate(category)

    @staticmethod
    async def create_category(db: AsyncSession, payload: CategoryCreateRequest, created_by: UUID) -> CategoryResponse:
        """
        Create a new category or restore a previously deleted one.
        Raises HTTPException with 400 if a category with the same name already exists.
        """
        # Prevent duplicate category names.
        existing_category = await CategoryRepository.get_by_name(
            db=db,
            category_name=payload.category_name.strip(),
        )

        if existing_category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category already exists.",
            )

        # If the category was deleted previously, restore it instead of creating a new one.
        deleted_category = await CategoryRepository.get_deleted_by_name(
            db=db,
            category_name=payload.category_name.strip(),
        )

        if deleted_category:
            deleted_category.category_name = payload.category_name.strip()
            deleted_category.description = payload.description
            deleted_category.status = CategoryStatusEnum.ACTIVE
            deleted_category.is_deleted = False
            deleted_category.deleted_by = None
            deleted_category.deleted_at = None
            deleted_category.updated_by = created_by

            category = await CategoryRepository.update(
                db=db,
                category=deleted_category,
            )

            return CategoryResponse.model_validate(category)

        # Create a fresh active category record.
        category = Category(
            category_name=payload.category_name.strip(),
            description=payload.description,
            status=CategoryStatusEnum.ACTIVE,
            created_by=created_by,
        )

        category = await CategoryRepository.create(
            db=db,
            category=category,
        )

        return CategoryResponse.model_validate(category)

    @staticmethod
    async def update_category(db: AsyncSession, category_id: UUID, payload: CategoryUpdateRequest, updated_by: UUID) -> CategoryResponse:
        """
        Update an existing category's name and/or description.
        Raises HTTPException with 404 if the category does not exist.
        Raises HTTPException with 400 if a category with the new name already exists.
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

        if payload.category_name is not None:
            # Ensure the new name does not conflict with another category.
            existing_category = await CategoryRepository.get_by_name(
                db=db,
                category_name=payload.category_name.strip(),
            )

            if (existing_category and existing_category.category_id != category.category_id):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Category already exists.",
                )

            category.category_name = payload.category_name.strip()

        if payload.description is not None:
            category.description = payload.description.strip()

        category.updated_by = updated_by

        category = await CategoryRepository.update(
            db=db,
            category=category,
        )

        return CategoryResponse.model_validate(category)

    @staticmethod
    async def update_category_status(db: AsyncSession, category_id: UUID, payload: CategoryStatusUpdateRequest, updated_by: UUID) -> CategoryResponse:
        """
        Update the status of a category.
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

        # Update category status and audit metadata.
        category.status = payload.status
        category.updated_by = updated_by

        category = await CategoryRepository.update(
            db=db,
            category=category,
        )

        return CategoryResponse.model_validate(category)

    @staticmethod
    async def delete_category(db: AsyncSession, category_id: UUID, deleted_by: UUID) -> dict[str, str]:
        """
        Soft delete a category.
        Raises HTTPException with 404 if the category does not exist.
        Raises HTTPException with 400 if the category has sub-categories or courses.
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

        has_subcategories = await CategoryRepository.has_subcategories(
            db=db,
            category_id=category_id,
        )

        if has_subcategories:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete category with sub-categories.",
            )

        has_courses = await CategoryRepository.has_courses(
            db=db,
            category_id=category_id,
        )

        if has_courses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete category with courses.",
            )

        # Soft delete the category and persist deletion metadata.
        category.is_deleted = True
        category.deleted_by = deleted_by
        category.deleted_at = datetime.now(timezone.utc)

        await CategoryRepository.soft_delete(
            db=db,
            category=category,
        )

        return {
            "message": "Category deleted successfully."
        }
