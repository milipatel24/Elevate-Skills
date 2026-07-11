from uuid import UUID

from app.rag.retrieval.retriever import Retriever, RetrievedChunk


class RetrieverService:
    """Service layer for course document retrieval."""

    def __init__(self, retriever: Retriever | None = None) -> None:
        self.retriever = retriever or Retriever()

    async def retrieve_context(
        self,
        query: str,
        course_id: UUID,
    ) -> list[RetrievedChunk]:
        """
        Retrieve relevant document chunks for a query within a course.

        Args:
            query: Search query or student question.
            course_id: Course scope filter.

        Returns:
            Top ranked chunks from the course only.
        """
        return await self.retriever.retrieve(
            query=query,
            course_id=course_id,
        )

    async def get_formatted_context(
        self,
        query: str,
        course_id: UUID,
    ) -> str:
        """Retrieve and format chunks as LLM context string."""
        chunks = await self.retrieve_context(query, course_id)
        return Retriever.format_context(chunks)
