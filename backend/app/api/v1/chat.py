from uuid import UUID

from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.instructor_helpers import get_instructor_profile_id
from app.db.session import get_db
from app.dependencies import require_roles
from app.models.enums import RoleNameEnum
from app.models.user import User
from app.schemas.auth.token_schema import MessageResponse
from app.schemas.chat.chat_schema import (
    ChatMessageItem,
    ChatMessageRequest,
    ChatMessageResponse,
    ChatSessionDetailResponse,
    ChatSessionListResponse,
)
from app.schemas.document.course_document_schema import CourseDocumentListResponse
from app.services.chatbot_service import ChatbotService
from app.services.course_document_service import CourseDocumentService

router = APIRouter(tags=["Course Chatbot"])


@router.post(
    "/student/courses/{course_id}/chat",
    response_model=ChatMessageResponse,
    status_code=status.HTTP_200_OK,
)
async def send_chat_message(
    course_id: UUID,
    payload: ChatMessageRequest,
    current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)),
    db: AsyncSession = Depends(get_db),
):
    """
    Send a message to the course AI tutor.

    Provide session_id to continue an existing conversation,
    or omit it to start a new session.
    """
    return await ChatbotService.send_message(
        db=db,
        user_id=current_user.user_id,
        course_id=course_id,
        payload=payload,
    )


@router.get(
    "/student/chat/sessions",
    response_model=ChatSessionListResponse,
    status_code=status.HTTP_200_OK,
)
async def list_chat_sessions(
    current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)),
    db: AsyncSession = Depends(get_db),
):
    """List all chat sessions for the logged-in student."""
    return await ChatbotService.list_sessions(
        db=db,
        user_id=current_user.user_id,
    )


@router.get(
    "/student/chat/sessions/{session_id}",
    response_model=ChatSessionDetailResponse,
    status_code=status.HTTP_200_OK,
)
async def get_chat_session(
    session_id: UUID,
    current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)),
    db: AsyncSession = Depends(get_db),
):
    """Get a chat session with its messages."""
    return await ChatbotService.get_session(
        db=db,
        user_id=current_user.user_id,
        session_id=session_id,
    )


@router.get(
    "/student/chat/history/{session_id}",
    response_model=list[ChatMessageItem],
    status_code=status.HTTP_200_OK,
)
async def get_chat_history(
    session_id: UUID,
    current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)),
    db: AsyncSession = Depends(get_db),
):
    """Get message history for a chat session."""
    return await ChatbotService.get_history(
        db=db,
        user_id=current_user.user_id,
        session_id=session_id,
    )


@router.delete(
    "/student/chat/{session_id}",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
)
async def delete_chat_session(
    session_id: UUID,
    current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)),
    db: AsyncSession = Depends(get_db),
):
    """Delete a chat session."""
    result = await ChatbotService.delete_session(
        db=db,
        user_id=current_user.user_id,
        session_id=session_id,
    )
    return MessageResponse(message=result["message"])


@router.post(
    "/instructor/courses/{course_id}/documents",
    response_model=CourseDocumentListResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_course_documents(
    course_id: UUID,
    documents: list[UploadFile] = File(...),
    current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR.value)),
    db: AsyncSession = Depends(get_db),
):
    """
    Upload one or more PDF documents for a course.
    Triggers background ingestion for each uploaded file.
    """
    instructor_id = await get_instructor_profile_id(
        db=db,
        user_id=current_user.user_id,
    )

    return await CourseDocumentService.upload_documents(
        db=db,
        course_id=course_id,
        instructor_id=instructor_id,
        uploaded_by=current_user.user_id,
        files=documents,
    )


@router.get(
    "/instructor/courses/{course_id}/documents",
    response_model=CourseDocumentListResponse,
    status_code=status.HTTP_200_OK,
)
async def list_course_documents(
    course_id: UUID,
    current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR.value)),
    db: AsyncSession = Depends(get_db),
):
    """List all documents for a course."""
    instructor_id = await get_instructor_profile_id(
        db=db,
        user_id=current_user.user_id,
    )

    return await CourseDocumentService.list_documents(
        db=db,
        course_id=course_id,
        instructor_id=instructor_id,
    )


@router.delete(
    "/instructor/courses/{course_id}/documents/{document_id}",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
)
async def delete_course_document(
    course_id: UUID,
    document_id: UUID,
    current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR.value)),
    db: AsyncSession = Depends(get_db),
):
    """Delete a course document and remove its vectors from ChromaDB."""
    instructor_id = await get_instructor_profile_id(
        db=db,
        user_id=current_user.user_id,
    )

    result = await CourseDocumentService.delete_document(
        db=db,
        course_id=course_id,
        document_id=document_id,
        instructor_id=instructor_id,
        deleted_by=current_user.user_id,
    )

    return MessageResponse(message=result["message"])
