from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.chat_message import ChatMessage
from app.models.chat_session import ChatSession


class ChatRepository:

    @staticmethod
    async def create_session(
        db: AsyncSession,
        session: ChatSession,
    ) -> ChatSession:
        """Create a new chat session."""
        db.add(session)
        await db.commit()
        await db.refresh(session)
        return session

    @staticmethod
    async def get_session_by_id(
        db: AsyncSession,
        session_id: UUID,
        user_id: UUID | None = None,
    ) -> ChatSession | None:
        """Get a chat session, optionally scoped to a user."""
        stmt = select(ChatSession).where(
            ChatSession.session_id == session_id,
            ChatSession.is_deleted.is_(False),
        )

        if user_id is not None:
            stmt = stmt.where(ChatSession.user_id == user_id)

        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_sessions_by_user(
        db: AsyncSession,
        user_id: UUID,
        course_id: UUID | None = None,
    ) -> list[ChatSession]:
        """List chat sessions for a user, optionally filtered by course."""
        stmt = (
            select(ChatSession)
            .where(
                ChatSession.user_id == user_id,
                ChatSession.is_deleted.is_(False),
            )
            .order_by(ChatSession.created_at.desc())
        )

        if course_id is not None:
            stmt = stmt.where(ChatSession.course_id == course_id)

        result = await db.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def soft_delete_session(
        db: AsyncSession,
        session: ChatSession,
        deleted_by: UUID,
    ) -> None:
        """Soft delete a chat session."""
        session.is_deleted = True
        session.deleted_by = deleted_by
        session.deleted_at = datetime.now(timezone.utc)
        await db.commit()

    @staticmethod
    async def create_message(
        db: AsyncSession,
        message: ChatMessage,
    ) -> ChatMessage:
        """Store a chat message."""
        db.add(message)
        await db.commit()
        await db.refresh(message)
        return message

    @staticmethod
    async def get_messages_by_session(
        db: AsyncSession,
        session_id: UUID,
    ) -> list[ChatMessage]:
        """Get all messages for a session ordered chronologically."""
        stmt = (
            select(ChatMessage)
            .where(
                ChatMessage.session_id == session_id,
                ChatMessage.is_deleted.is_(False),
            )
            .order_by(ChatMessage.created_at.asc())
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def get_session_with_messages(
        db: AsyncSession,
        session_id: UUID,
        user_id: UUID,
    ) -> ChatSession | None:
        """Get session with eagerly loaded messages."""
        stmt = (
            select(ChatSession)
            .where(
                ChatSession.session_id == session_id,
                ChatSession.user_id == user_id,
                ChatSession.is_deleted.is_(False),
            )
            .options(selectinload(ChatSession.messages))
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    @staticmethod
    async def update_session(
        db: AsyncSession,
        session: ChatSession,
    ) -> ChatSession:
        """Persist session updates."""
        await db.commit()
        await db.refresh(session)
        return session
