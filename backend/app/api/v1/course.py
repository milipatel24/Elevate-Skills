from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.dependencies import get_current_user, require_roles
from app.models.enums import CourseLevelEnum, CourseStatusEnum, RoleNameEnum
from app.models.user import User
from app.api.v1.instructor_helpers import get_instructor_profile_id
from app.schemas.auth.token_schema import MessageResponse
from app.schemas.course.course import (
    CourseCreateRequest,
    CourseListResponse,
    CourseResponse,
    CourseUpdateRequest,
    PublicCurriculumSectionResponse,
)
from app.services.cloudinary_service import CloudinaryService
from app.services.course_document_service import CourseDocumentService
from app.services.course_service import CourseService

router = APIRouter(
    prefix="",
    tags=["Courses"],
)


@router.post("/instructor/courses", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
async def create_course(
    
    # Text fields as Form()
    title: str                    = Form(..., min_length=3, max_length=255),
    description: str | None       = Form(default=None),
    short_description: str | None = Form(default=None),
    category_id: UUID | None      = Form(default=None),
    sub_category_id: UUID | None  = Form(default=None),
    suggested_category: str | None    = Form(default=None),
    suggested_subcategory: str | None = Form(default=None),
    level: CourseLevelEnum | None     = Form(default=None),
    language: str | None              = Form(default=None),
    price: Decimal | None             = Form(default=None),
    discount_percentage: Decimal | None = Form(default=None),

    # Thumbnail file optional 
    thumbnail: UploadFile | None = File(default=None),

    # Course PDF documents optional
    documents: list[UploadFile] = File(default=[]),

    # Auth + DB
    current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR.value)),
    db: AsyncSession   = Depends(get_db),
):
    """
    Create a new course.
    Send as multipart/form-data. All text fields are Form fields.
    Thumbnail image is optional : JPEG, PNG, or WebP, max 5MB.
    Only instructors can create courses.
    """

    # Upload thumbnail if provided
    thumbnail_url: str | None = None
    if thumbnail is not None:
        thumbnail_url = await CloudinaryService.upload_thumbnail(file=thumbnail)

    # Build schema object for validation
    # (Pydantic validates min_length, ge, le etc. on the values)
    payload = CourseCreateRequest(
        title=title,
        description=description,
        short_description=short_description,
        category_id=category_id,
        sub_category_id=sub_category_id,
        suggested_category=suggested_category,
        suggested_subcategory=suggested_subcategory,
        level=level,
        language=language,
        price=price,
        discount_percentage=discount_percentage,
    )

    instructor_id = await get_instructor_profile_id(
        db=db,
        user_id=current_user.user_id,
    )

    course_response = await CourseService.create_course(
        db=db,
        instructor_id=instructor_id,
        created_by=current_user.user_id,
        payload=payload,
        thumbnail_url=thumbnail_url,
    )

    if documents:
        await CourseDocumentService.upload_documents(
            db=db,
            course_id=course_response.course_id,
            instructor_id=instructor_id,
            uploaded_by=current_user.user_id,
            files=documents,
        )

    return course_response


@router.get("/instructor/courses/my-courses", response_model=CourseListResponse, status_code=status.HTTP_200_OK)
async def get_my_courses(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    status_filter: CourseStatusEnum | None = Query(default=None),
    search: str | None = Query(default=None),
    current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR.value)),
    db: AsyncSession = Depends(get_db),
):
    """Get all courses created by the logged-in instructor."""

    instructor_id = await get_instructor_profile_id(
        db=db,
        user_id=current_user.user_id,
    )

    return await CourseService.get_my_courses(
        db=db,
        instructor_id=instructor_id,
        page=page,
        limit=limit,
        status_filter=status_filter,
        search=search,
    )


@router.get("/instructor/courses/{course_id}", response_model=CourseResponse)
async def get_course(
    course_id: UUID,
    current_user: User = Depends(
        require_roles(RoleNameEnum.INSTRUCTOR.value)
    ),
    db: AsyncSession = Depends(get_db),
):
    instructor_id = await get_instructor_profile_id(
        db=db,
        user_id=current_user.user_id,
    )

    return await CourseService.get_course(
        db=db,
        course_id=course_id,
        instructor_id=instructor_id,
    )


@router.patch("/instructor/courses/{course_id}", response_model=CourseResponse, status_code=status.HTTP_200_OK)
async def update_course(
    course_id: UUID,

    # Text fields as Form() 
    title: str | None = Form(default=None),
    description: str | None = Form(default=None),
    short_description: str | None = Form(default=None),
    category_id: UUID | None = Form(default=None),
    sub_category_id: UUID | None = Form(default=None),
    suggested_category: str | None = Form(default=None),
    suggested_subcategory: str | None = Form(default=None),
    level: CourseLevelEnum | None = Form(default=None),
    language: str | None = Form(default=None),
    price: Decimal | None = Form(default=None),
    discount_percentage: Decimal | None = Form(default=None),

    # Thumbnail file optional
    thumbnail: UploadFile | None = File(default=None),

    # New PDF documents optional (only newly uploaded are ingested)
    documents: list[UploadFile] = File(default=[]),

    # Auth + DB
    current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR.value)),
    db: AsyncSession   = Depends(get_db),
):
    """
    Update a course. Send as multipart/form-data.
    Only send fields you want to update - all fields are optional.
    If thumbnail is provided, it replaces the existing one on Cloudinary.
    Only the owner instructor can update.
    """

    # Upload new thumbnail if provided
    thumbnail_url: str | None = None
    if thumbnail is not None:
        thumbnail_url = await CloudinaryService.upload_thumbnail(file=thumbnail)

    # Build schema object
    payload = CourseUpdateRequest(
        title=title,
        description=description,
        short_description=short_description,
        category_id=category_id,
        sub_category_id=sub_category_id,
        suggested_category=suggested_category,
        suggested_subcategory=suggested_subcategory,
        level=level,
        language=language,
        price=price,
        discount_percentage=discount_percentage,
    )

    instructor_id = await get_instructor_profile_id(
        db=db,
        user_id=current_user.user_id,
    )

    course_response = await CourseService.update_course(
        db=db,
        course_id=course_id,
        instructor_id=instructor_id,
        updated_by=current_user.user_id,
        payload=payload,
        thumbnail_url=thumbnail_url,
    )

    if documents:
        await CourseDocumentService.upload_documents(
            db=db,
            course_id=course_id,
            instructor_id=instructor_id,
            uploaded_by=current_user.user_id,
            files=documents,
        )

    return course_response


@router.delete("/instructor/courses/{course_id}", response_model=MessageResponse, status_code=status.HTTP_200_OK)
async def delete_course(
    course_id: UUID,
    current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR.value)),
    db: AsyncSession = Depends(get_db),
):
    """Soft delete a course. Only the owner instructor can delete."""

    instructor_id = await get_instructor_profile_id(
        db=db,
        user_id=current_user.user_id,
    )

    return await CourseService.delete_course(
        db=db,
        course_id=course_id,
        instructor_id=instructor_id,
        deleted_by=current_user.user_id,
    )


@router.patch("/instructor/courses/{course_id}/submit", response_model=CourseResponse, status_code=status.HTTP_200_OK)
async def submit_course(
    course_id: UUID,
    current_user: User = Depends(
        require_roles(RoleNameEnum.INSTRUCTOR.value)
    ),
    db: AsyncSession = Depends(get_db),
):
    """
    Submit a course for admin review.

    Allowed transitions:
      DRAFT : PENDING_APPROVAL
      REJECTED : PENDING_APPROVAL

    No request body needed.
    Only the owner instructor can submit.
    """

    instructor_id = await get_instructor_profile_id(
        db=db,
        user_id=current_user.user_id,
    )

    return await CourseService.submit_course(
        db=db,
        course_id=course_id,
        instructor_id=instructor_id,
        updated_by=current_user.user_id,
    )

@router.get("/public/courses", response_model=CourseListResponse, status_code=status.HTTP_200_OK)
async def get_public_courses(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),

    category_id: UUID | None = Query(default=None),
    sub_category_id: UUID | None = Query(default=None),

    level: CourseLevelEnum | None = Query(default=None),
    language: str | None = Query(default=None),
    search: str | None = Query(default=None),
    instructor_id: UUID | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    """
    Get published courses for public users.
    """

    return await CourseService.get_public_courses(
        db=db,
        page=page,
        limit=limit,
        category_id=category_id,
        sub_category_id=sub_category_id,
        level=level,
        language=language,
        search=search,
        instructor_id=instructor_id,
    )


@router.get("/public/courses/{course_id}", response_model=CourseResponse, status_code=status.HTTP_200_OK)
async def get_public_course(
    course_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Get published course details.
    """

    return await CourseService.get_public_course(
        db=db,
        course_id=course_id,
    )

@router.get("/public/courses/{course_id}/curriculum", response_model=list[PublicCurriculumSectionResponse], status_code=status.HTTP_200_OK)
async def get_public_course_curriculum(
    course_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Get public curriculum (sections and lessons) for a published course.
    """
    return await CourseService.get_public_course_curriculum(
        db=db,
        course_id=course_id,
    )

from app.schemas.instructor.instructor_profile_schema import PublicInstructorProfileResponse
from app.services.instructor_profile_service import InstructorProfileService

@router.get("/public/instructors/{instructor_id}", response_model=PublicInstructorProfileResponse, status_code=status.HTTP_200_OK)
async def get_public_instructor(
    instructor_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Get public instructor profile by ID.
    """
    return await InstructorProfileService.get_public_profile(
        db=db,
        instructor_id=instructor_id,
    )