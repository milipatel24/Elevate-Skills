from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.course import Course
from app.models.enums import CourseStatusEnum
from app.models.enums import CourseLevelEnum
from app.repositories.category_repository import CategoryRepository
from app.repositories.course_repository import CourseRepository
from app.repositories.subcategory_repository import SubCategoryRepository
from app.services.document_ingestion_service import DocumentIngestionService
from app.schemas.common.pagination import PaginationMeta
from app.schemas.course.course import (
    CourseCreateRequest,
    CourseListResponse,
    CourseResponse,
    CourseUpdateRequest,
    PublicCurriculumSectionResponse,
)
from app.schemas.lesson.lesson import LessonResponse
from app.repositories.section_repository import SectionRepository
from app.repositories.lesson_repository import LessonRepository
from app.utils.pagination import paginate


class CourseService:

    @staticmethod
    async def validate_taxonomy(db: AsyncSession, category_id: UUID | None, sub_category_id: UUID | None) -> None:
        """
        Validate category and sub-category relationship.
        Draft courses are allowed without taxonomy.
        """

        # Draft-first approach:
        # category and sub-category are optional.
        if category_id is None:
            return

        category = await CategoryRepository.get_by_id(
            db=db,
            category_id=category_id,
        )

        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found.",
            )

        if sub_category_id is None:
            return

        sub_category = await SubCategoryRepository.get_by_id(
            db=db,
            sub_category_id=sub_category_id,
        )

        if not sub_category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sub-category not found.",
            )

        if sub_category.category_id != category_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Sub-category does not belong to selected category.",
            )

    @staticmethod
    async def create_course(db: AsyncSession, instructor_id: UUID, created_by: UUID, payload: CourseCreateRequest, thumbnail_url: str | None) -> CourseResponse:
        """
        Create a new course with optional thumbnail URL.
        Thumbnail URL is generated separately by CloudinaryService if thumbnail file is provided.
        """

        # Validate taxonomy if provided
        await CourseService.validate_taxonomy(
            db=db,
            category_id=payload.category_id,
            sub_category_id=payload.sub_category_id,
        )

        course = Course(
            instructor_id=instructor_id,

            title=payload.title.strip(),

            description=(
                payload.description.strip()
                if payload.description
                else None
            ),

            short_description=(
                payload.short_description.strip()
                if payload.short_description
                else None
            ),

            category_id=payload.category_id,
            sub_category_id=payload.sub_category_id,

            suggested_category=(
                payload.suggested_category.strip()
                if payload.suggested_category
                else None
            ),

            suggested_subcategory=(
                payload.suggested_subcategory.strip()
                if payload.suggested_subcategory
                else None
            ),

            thumbnail_url=thumbnail_url,

            level=payload.level,

            language=(
                payload.language.strip()
                if payload.language
                else None
            ),

            price=payload.price,
            discount_percentage=payload.discount_percentage,

            course_status=CourseStatusEnum.DRAFT,

            created_by=created_by,
        )

        course = await CourseRepository.create(
            db=db,
            course=course,
        )

        return CourseResponse.model_validate(course)

    @staticmethod
    async def get_course(db: AsyncSession, course_id: UUID, instructor_id: UUID) -> CourseResponse:
        """
        Get single course by ID for the owner instructor.
         - Instructors can only access their own courses.
         - Admins have separate endpoints to access all courses.
         - Public courses are accessed via public endpoints.
        """

        course = await CourseRepository.get_by_id(
            db=db,
            course_id=course_id,
        )

        if not course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Course not found.",
            )

        if course.instructor_id != instructor_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not allowed to access this course.",
            )

        return CourseResponse.model_validate(course)

    @staticmethod
    async def get_my_courses(db: AsyncSession, instructor_id: UUID, page: int, limit: int, status_filter: CourseStatusEnum | None = None, search: str | None = None) -> CourseListResponse:
        """
        Get all courses created by the logged-in instructor.
        """

        offset = (page - 1) * limit

        courses = await CourseRepository.get_by_instructor(
            db=db,
            instructor_id=instructor_id,
            offset=offset,
            limit=limit,
            status=status_filter,
            search=search,
        )

        total_records = await CourseRepository.count_by_instructor(
            db=db,
            instructor_id=instructor_id,
            status=status_filter,
            search=search,
        )

        pagination_data = paginate(
            page=page,
            limit=limit,
            total_records=total_records,
        )

        return CourseListResponse(
            items=[
                CourseResponse.model_validate(course)
                for course in courses
            ],
            pagination=PaginationMeta(**pagination_data),
        )

    @staticmethod
    async def update_course(db: AsyncSession, course_id: UUID, instructor_id: UUID, updated_by: UUID, payload: CourseUpdateRequest, thumbnail_url: str | None) -> CourseResponse:
        """
        Update a course with optional thumbnail URL.
        Thumbnail URL is generated separately by CloudinaryService if thumbnail file is provided.
        """

        course = await CourseRepository.get_by_id(
            db=db,
            course_id=course_id,
        )

        if not course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Course not found.",
            )

        # Only owner instructor can update
        if course.instructor_id != instructor_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not allowed to update this course.",
            )

        # Recommended restriction
        if course.course_status == CourseStatusEnum.PUBLISHED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Published courses cannot be edited.",
            )

        # Validate updated taxonomy
        new_category_id = (
            payload.category_id
            if payload.category_id is not None
            else course.category_id
        )

        new_sub_category_id = (
            payload.sub_category_id
            if payload.sub_category_id is not None
            else course.sub_category_id
        )

        await CourseService.validate_taxonomy(
            db=db,
            category_id=new_category_id,
            sub_category_id=new_sub_category_id,
        )

        if payload.title is not None:
            course.title = payload.title.strip()

        if payload.description is not None:
            course.description = payload.description.strip()

        if payload.short_description is not None:
            course.short_description = payload.short_description.strip()

        if payload.category_id is not None:
            course.category_id = payload.category_id

        if payload.sub_category_id is not None:
            course.sub_category_id = payload.sub_category_id

        if payload.suggested_category is not None:
            course.suggested_category = (
                payload.suggested_category.strip()
            )

        if payload.suggested_subcategory is not None:
            course.suggested_subcategory = (
                payload.suggested_subcategory.strip()
            )

        if thumbnail_url is not None:
            course.thumbnail_url = thumbnail_url

        if payload.level is not None:
            course.level = payload.level

        if payload.language is not None:
            course.language = payload.language.strip()

        if payload.price is not None:
            course.price = payload.price

        if payload.discount_percentage is not None:
            course.discount_percentage = payload.discount_percentage

        course.updated_by = updated_by

        course = await CourseRepository.update(
            db=db,
            course=course,
        )

        return CourseResponse.model_validate(course)

    @staticmethod
    async def delete_course(db: AsyncSession, course_id: UUID, instructor_id: UUID, deleted_by: UUID) -> dict:
        """
        Soft delete a course by setting is_deleted to True.
        Only the owner instructor can delete.
        """
        course = await CourseRepository.get_by_id(
            db=db,
            course_id=course_id,
        )

        if not course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Course not found.",
            )

        if course.instructor_id != instructor_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not allowed to delete this course.",
            )

        course.is_deleted = True
        course.deleted_by = deleted_by

        await CourseRepository.soft_delete(
            db=db,
            course=course,
        )

        await DocumentIngestionService.delete_course_vectors(course_id)

        return {
            "message": "Course deleted successfully."
        }


    @staticmethod
    async def submit_course(db: AsyncSession, course_id: UUID, instructor_id: UUID, updated_by: UUID) -> CourseResponse:
        """
        Submit a course for admin review.
        """
        
        course = await CourseRepository.get_by_id(
            db=db,
            course_id=course_id,
        )

        if not course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Course not found.",
            )

        # Only the owner instructor can submit
        if course.instructor_id != instructor_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not allowed to submit this course.",
            )

        # Only DRAFT, REJECTED, and CHANGES_REQUESTED courses can be submitted
        if course.course_status not in (CourseStatusEnum.DRAFT, CourseStatusEnum.REJECTED, CourseStatusEnum.CHANGES_REQUESTED):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Course cannot be submitted. Current status is '{course.course_status.value}'. "
                    f"Only DRAFT, REJECTED or CHANGES_REQUESTED courses can be submitted."
                ),
            )

        course.course_status = CourseStatusEnum.PENDING_APPROVAL
        course.updated_by = updated_by

        course = await CourseRepository.update(
            db=db,
            course=course,
        )

        return CourseResponse.model_validate(course)
    
    @staticmethod
    async def get_public_courses(
        db: AsyncSession,
        page: int,
        limit: int,
        category_id: UUID | None = None,
        sub_category_id: UUID | None = None,
        level: CourseLevelEnum | None = None,
        language: str | None = None,
        search: str | None = None,
        instructor_id: UUID | None = None,
    ) -> CourseListResponse:
        """
        Get published courses for public listing with optional filters.
        Only courses with course_status = PUBLISHED and is_deleted = False are returned.
        """
        offset = (page - 1) * limit

        courses = await CourseRepository.get_public_courses(
            db=db,
            offset=offset,
            limit=limit,
            category_id=category_id,
            sub_category_id=sub_category_id,
            level=level,
            language=language,
            search=search,
            instructor_id=instructor_id,
        )

        total_records = await CourseRepository.count_public_courses(
            db=db,
            category_id=category_id,
            sub_category_id=sub_category_id,
            level=level,
            language=language,
            search=search,
            instructor_id=instructor_id,
        )

        pagination_data = paginate(
            page=page,
            limit=limit,
            total_records=total_records,
        )

        return CourseListResponse(
            items=[
                CourseResponse.model_validate(course)
                for course in courses
            ],
            pagination=PaginationMeta(**pagination_data),
        )


    @staticmethod
    async def get_public_course(db: AsyncSession, course_id: UUID) -> CourseResponse:
        """
        Get published course details by ID.
        Only courses with course_status = PUBLISHED and is_deleted = False can be accessed.
        """
        
        course = await CourseRepository.get_public_course_by_id(
            db=db,
            course_id=course_id,
        )

        if not course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Published course not found.",
            )

        return CourseResponse.model_validate(course)
    
    @staticmethod
    async def get_public_course_curriculum(db: AsyncSession, course_id: UUID) -> list[PublicCurriculumSectionResponse]:
        """
        Get curriculum (sections and lessons) for a published course.
        """
        
        course = await CourseRepository.get_public_course_by_id(
            db=db,
            course_id=course_id,
        )

        if not course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Published course not found.",
            )

        sections = await SectionRepository.get_by_course(db=db, course_id=course_id)
        
        curriculum = []
        for section in sections:
            lessons = await LessonRepository.get_by_section_ordered(db=db, section_id=section.section_id)
            
            section_data = {
                "section_id": section.section_id,
                "title": section.title,
                "description": section.description,
                "sort_order": section.sort_order,
                "lessons": [LessonResponse.model_validate(lesson) for lesson in lessons]
            }
            curriculum.append(PublicCurriculumSectionResponse(**section_data))
            
        return curriculum