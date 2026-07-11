"""RAG chain orchestrating retrieval and LLM generation."""

from uuid import UUID

from app.rag.memory.session_memory import SessionMemory
from app.rag.prompts.chatbot_prompt import SYSTEM_PROMPT, build_user_prompt
from app.rag.retrieval.retriever import Retriever
from app.services.groq_service import GroqService


class RAGChain:
    """End-to-end RAG pipeline: retrieve context and generate answer."""

    def __init__(
        self,
        retriever: Retriever | None = None,
        groq_service: GroqService | None = None,
    ) -> None:
        self.retriever = retriever or Retriever()
        self.groq = groq_service or GroqService()

    async def run(
        self,
        question: str,
        course_id: UUID,
        history: list[dict[str, str]] | None = None,
    ) -> str:
        """
        Execute RAG: retrieve relevant chunks and generate an answer.

        Args:
            question: Student's question.
            course_id: Course scope for retrieval.
            history: Previous conversation turns.

        Returns:
            Assistant response text.
        """
        chunks = await self.retriever.retrieve(
            query=question,
            course_id=course_id,
        )

        context = Retriever.format_context(chunks)
        user_prompt = build_user_prompt(
            context=context,
            question=question,
            history=history,
        )

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ]

        return await self.groq.generate(messages=messages)
