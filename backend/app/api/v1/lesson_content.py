from uuid import UUID

from fastapi import APIRouter, Depends, status, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies import get_db, require_roles, get_current_user
from app.models.user import User
from app.models.role import RoleNameEnum
from app.schemas.lesson.video import (
    VideoResponse,
    VideoUpdateRequest,
)
from app.schemas.lesson.article import (
    ArticleCreateRequest,
    ArticleResponse,
    ArticleUpdateRequest,
)
from app.schemas.lesson.lesson import MessageResponse, LessonResponse
from app.services.lesson_service import LessonService
from app.services.video_service import VideoService
from app.services.article_service import ArticleService
from app.services.cloudinary_service import CloudinaryService

router = APIRouter(
    tags=["Lesson Content"],
)


@router.post("/instructor/lessons/{lesson_id}/video", response_model=VideoResponse, status_code=status.HTTP_201_CREATED)
async def create_video(
    lesson_id: UUID,
    video_file: UploadFile = File(...),
    video_source: str | None = Form(None),
    thumbnail_file: UploadFile | None = File(None),
    duration_seconds: int | None = Form(None),
    processing_status: str = Form("pending"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR)),
):
    """
    Upload and create a new video for a lesson.
    Only the owner instructor can upload videos.
    Lessons can only have either a video or an article.
    """
    thumbnail_url: str | None = None
    if thumbnail_file is not None:
        thumbnail_url = await CloudinaryService.upload_thumbnail(file=thumbnail_file)

    return await VideoService.create_video(
        db=db,
        lesson_id=lesson_id,
        video_file=video_file,
        video_source=video_source,
        thumbnail_url=thumbnail_url,
        duration_seconds=duration_seconds,
        processing_status=processing_status,
        instructor_id=current_user.instructor_profile.instructor_profile_id,
    )


@router.put("/instructor/lessons/{lesson_id}/video", response_model=VideoResponse)
async def update_video(
    lesson_id: UUID,
    payload: VideoUpdateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR)),
):
    """
    Update the metadata of an existing lesson video.
    Only the owner instructor can update.
    """
    return await VideoService.update_video(
        db=db,
        lesson_id=lesson_id,
        payload=payload,
        instructor_id=current_user.instructor_profile.instructor_profile_id,
    )


@router.delete("/instructor/lessons/{lesson_id}/video", response_model=MessageResponse, status_code=status.HTTP_200_OK)
async def delete_video(
    lesson_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR)),
):
    """
    Delete a video from a lesson.
    Only the owner instructor can delete.
    """
    return await VideoService.delete_video(
        db=db,
        lesson_id=lesson_id,
        instructor_id=current_user.instructor_profile.instructor_profile_id,
    )


@router.post("/instructor/lessons/{lesson_id}/article", response_model=ArticleResponse, status_code=status.HTTP_201_CREATED)
async def create_article(
    lesson_id: UUID,
    payload: ArticleCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR)),
):
    """
    Create a new article for a lesson.
    Only the owner instructor can create articles.
    Lessons can only have either a video or an article.
    """
    return await ArticleService.create_article(
        db=db,
        lesson_id=lesson_id,
        payload=payload,
        instructor_id=current_user.instructor_profile.instructor_profile_id,
    )


@router.put("/instructor/lessons/{lesson_id}/article", response_model=ArticleResponse)
async def update_article(
    lesson_id: UUID,
    payload: ArticleUpdateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR)),
):
    """
    Update the content of an existing lesson article.
    Only the owner instructor can update.
    """
    return await ArticleService.update_article(
        db=db,
        lesson_id=lesson_id,
        payload=payload,
        instructor_id=current_user.instructor_profile.instructor_profile_id,
    )


@router.delete("/instructor/lessons/{lesson_id}/article", response_model=MessageResponse, status_code=status.HTTP_200_OK)
async def delete_article(
    lesson_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR)),
):
    """
    Delete an article from a lesson.
    Only the owner instructor can delete.
    """
    return await ArticleService.delete_article(
        db=db,
        lesson_id=lesson_id,
        instructor_id=current_user.instructor_profile.instructor_profile_id,
    )


@router.get("/lessons/{lesson_id}/video", response_model=VideoResponse)
async def get_video(
    lesson_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get the video content of a lesson.
    Requires the user to be enrolled in the course, unless it is a preview lesson.
    """
    return await VideoService.get_video(
        db=db,
        lesson_id=lesson_id,
        user_id=current_user.user_id,
    )


@router.get("/lessons/{lesson_id}/article", response_model=ArticleResponse)
async def get_article(
    lesson_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get the article content of a lesson.
    Requires the user to be enrolled in the course, unless it is a preview lesson.
    """
    return await ArticleService.get_article(
        db=db,
        lesson_id=lesson_id,
        user_id=current_user.user_id,
    )



