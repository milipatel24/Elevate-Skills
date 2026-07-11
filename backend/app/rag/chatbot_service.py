"""RAG chatbot orchestration within the rag package."""

from uuid import UUID

from app.models.chat_message import ChatMessage
from app.rag.chains.rag_chain import RAGChain
from app.rag.memory.session_memory import SessionMemory


class RagChatbotService:
    """Generate AI tutor responses using course-specific RAG."""

    def __init__(self, rag_chain: RAGChain | None = None) -> None:
        self.rag_chain = rag_chain or RAGChain()

    async def generate_response(
        self,
        question: str,
        course_id: UUID,
        prior_messages: list[ChatMessage],
    ) -> str:
        """
        Generate a tutor response grounded in course material.

        Args:
            question: Current student message.
            course_id: Course scope for retrieval.
            prior_messages: Previous session messages (excluding current).

        Returns:
            Assistant response text.
        """
        history = SessionMemory.format_messages(prior_messages)

        return await self.rag_chain.run(
            question=question,
            course_id=course_id,
            history=history,
        )
