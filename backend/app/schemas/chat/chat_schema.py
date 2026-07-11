from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ChatMessageRequest(BaseModel):
    """Request body for sending a chat message."""

    session_id: UUID | None = None
    message: str = Field(..., min_length=1, max_length=4000)


class ChatMessageResponse(BaseModel):
    """Response after sending a chat message."""

    session_id: UUID
    user_message: str
    assistant_message: str


class ChatMessageItem(BaseModel):
    """Single message in chat history."""

    model_config = ConfigDict(from_attributes=True)

    message_id: UUID
    session_id: UUID
    sender_type: str
    message_text: str
    created_at: datetime


class ChatSessionResponse(BaseModel):
    """Chat session summary."""

    model_config = ConfigDict(from_attributes=True)

    session_id: UUID
    user_id: UUID
    course_id: UUID
    title: str | None
    created_at: datetime
    updated_at: datetime | None


class ChatSessionDetailResponse(ChatSessionResponse):
    """Chat session with messages."""

    messages: list[ChatMessageItem] = []


class ChatSessionListResponse(BaseModel):
    """List of chat sessions."""

    items: list[ChatSessionResponse]
