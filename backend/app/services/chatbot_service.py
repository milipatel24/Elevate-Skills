from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.chat_message import ChatMessage
from app.models.chat_session import ChatSession
from app.rag.chatbot_service import RagChatbotService
from app.repositories.chat_repository import ChatRepository
from app.repositories.enrollment_repository import EnrollmentRepository
from app.schemas.chat.chat_schema import (
    ChatMessageItem,
    ChatMessageRequest,
    ChatMessageResponse,
    ChatSessionDetailResponse,
    ChatSessionListResponse,
    ChatSessionResponse,
)


class ChatbotService:
    """Business logic for student course chatbot."""

    @staticmethod
    async def _verify_enrollment(
        db: AsyncSession,
        user_id: UUID,
        course_id: UUID,
    ) -> None:
        """Ensure the student is actively enrolled in the course."""
        student_id = await EnrollmentRepository.get_student_profile_id(
            db=db,
            user_id=user_id,
        )

        if not student_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student profile not found.",
            )

        enrollment = await EnrollmentRepository.get_enrollment_by_course(
            db=db,
            student_id=student_id,
            course_id=course_id,
        )

        if not enrollment:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You must be enrolled in this course to use the chatbot.",
            )

    @staticmethod
    async def send_message(
        db: AsyncSession,
        user_id: UUID,
        course_id: UUID,
        payload: ChatMessageRequest,
    ) -> ChatMessageResponse:
        """
        Process a student chat message and return AI tutor response.

        Creates a new session if session_id is not provided.
        """
        await ChatbotService._verify_enrollment(
            db=db,
            user_id=user_id,
            course_id=course_id,
        )

        session: ChatSession | None = None

        if payload.session_id:
            session = await ChatRepository.get_session_by_id(
                db=db,
                session_id=payload.session_id,
                user_id=user_id,
            )

            if not session:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Chat session not found.",
                )

            if session.course_id != course_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Session does not belong to this course.",
                )
        else:
            title = payload.message[:80].strip()
            session = ChatSession(
                user_id=user_id,
                course_id=course_id,
                title=title,
                created_by=user_id,
            )
            session = await ChatRepository.create_session(db=db, session=session)

        prior_messages = await ChatRepository.get_messages_by_session(
            db=db,
            session_id=session.session_id,
        )

        rag_service = RagChatbotService()
        assistant_text = await rag_service.generate_response(
            question=payload.message,
            course_id=course_id,
            prior_messages=prior_messages,
        )

        user_message = ChatMessage(
            session_id=session.session_id,
            sender_type="user",
            message_text=payload.message,
            created_by=user_id,
        )
        await ChatRepository.create_message(db=db, message=user_message)

        assistant_message = ChatMessage(
            session_id=session.session_id,
            sender_type="assistant",
            message_text=assistant_text,
            created_by=user_id,
        )
        await ChatRepository.create_message(db=db, message=assistant_message)

        return ChatMessageResponse(
            session_id=session.session_id,
            user_message=payload.message,
            assistant_message=assistant_text,
        )

    @staticmethod
    async def list_sessions(
        db: AsyncSession,
        user_id: UUID,
        course_id: UUID | None = None,
    ) -> ChatSessionListResponse:
        """List chat sessions for the current user."""
        sessions = await ChatRepository.get_sessions_by_user(
            db=db,
            user_id=user_id,
            course_id=course_id,
        )

        return ChatSessionListResponse(
            items=[
                ChatSessionResponse.model_validate(session)
                for session in sessions
            ],
        )

    @staticmethod
    async def get_session(
        db: AsyncSession,
        user_id: UUID,
        session_id: UUID,
    ) -> ChatSessionDetailResponse:
        """Get a single chat session with messages."""
        session = await ChatRepository.get_session_with_messages(
            db=db,
            session_id=session_id,
            user_id=user_id,
        )

        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat session not found.",
            )

        active_messages = sorted(
            [m for m in session.messages if not m.is_deleted],
            key=lambda m: m.created_at,
        )

        return ChatSessionDetailResponse(
            session_id=session.session_id,
            user_id=session.user_id,
            course_id=session.course_id,
            title=session.title,
            created_at=session.created_at,
            updated_at=session.updated_at,
            messages=[
                ChatMessageItem.model_validate(message)
                for message in active_messages
            ],
        )

    @staticmethod
    async def get_history(
        db: AsyncSession,
        user_id: UUID,
        session_id: UUID,
    ) -> list[ChatMessageItem]:
        """Get message history for a session."""
        session = await ChatRepository.get_session_by_id(
            db=db,
            session_id=session_id,
            user_id=user_id,
        )

        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat session not found.",
            )

        messages = await ChatRepository.get_messages_by_session(
            db=db,
            session_id=session_id,
        )

        return [ChatMessageItem.model_validate(message) for message in messages]

    @staticmethod
    async def delete_session(
        db: AsyncSession,
        user_id: UUID,
        session_id: UUID,
    ) -> dict:
        """Soft delete a chat session."""
        session = await ChatRepository.get_session_by_id(
            db=db,
            session_id=session_id,
            user_id=user_id,
        )

        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat session not found.",
            )

        await ChatRepository.soft_delete_session(
            db=db,
            session=session,
            deleted_by=user_id,
        )

        return {"message": "Chat session deleted successfully."}
