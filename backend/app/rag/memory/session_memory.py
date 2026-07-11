"""Conversation memory helpers for chat sessions."""

from app.core.config import CHAT_MEMORY_EXCHANGES
from app.models.chat_message import ChatMessage


class SessionMemory:
    """Load and format conversation history from stored messages."""

    @staticmethod
    def format_messages(
        messages: list[ChatMessage],
        max_exchanges: int = CHAT_MEMORY_EXCHANGES,
    ) -> list[dict[str, str]]:
        """
        Convert stored messages to LLM-ready format, keeping last N exchanges.

        One exchange = one user message + one assistant response.

        Args:
            messages: All messages for a session, ordered by created_at.
            max_exchanges: Maximum number of user/assistant pairs to include.

        Returns:
            List of dicts with 'role' and 'content' keys.
        """
        formatted: list[dict[str, str]] = []

        for message in messages:
            role = "user" if message.sender_type == "user" else "assistant"
            formatted.append(
                {
                    "role": role,
                    "content": message.message_text,
                }
            )

        max_messages = max_exchanges * 2
        if len(formatted) > max_messages:
            formatted = formatted[-max_messages:]

        return formatted
