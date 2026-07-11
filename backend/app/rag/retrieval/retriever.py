"""Vector similarity retriever for course documents."""

from dataclasses import dataclass
from uuid import UUID

from app.core.config import RETRIEVAL_RETURN_K, RETRIEVAL_TOP_K
from app.rag.embeddings.embedding_model import EmbeddingModel
from app.rag.vectordb.chroma_client import ChromaClient


@dataclass
class RetrievedChunk:
    """A retrieved document chunk with metadata."""

    text: str
    course_id: str
    document_id: str
    page_number: int
    chunk_index: int
    source_filename: str
    distance: float


class Retriever:
    """Similarity search over course document vectors."""

    def __init__(
        self,
        chroma_client: ChromaClient | None = None,
        embedding_model: EmbeddingModel | None = None,
    ) -> None:
        self.chroma = chroma_client or ChromaClient.get_instance()
        self.embeddings = embedding_model or EmbeddingModel()

    async def retrieve(
        self,
        query: str,
        course_id: UUID,
        top_k: int = RETRIEVAL_TOP_K,
        return_k: int = RETRIEVAL_RETURN_K,
    ) -> list[RetrievedChunk]:
        """
        Retrieve the most relevant chunks for a query within a course.

        Performs similarity search with top_k candidates, returns top return_k.

        Args:
            query: Student question or search text.
            course_id: Course to filter retrieval scope.
            top_k: Number of candidates from vector search.
            return_k: Number of chunks to return after ranking.

        Returns:
            List of RetrievedChunk objects, never from other courses.
        """
        query_embedding = (await self.embeddings.encode_async([query]))[0]

        results = self.chroma.query(
            query_embedding=query_embedding,
            course_id=course_id,
            n_results=top_k,
        )

        chunks: list[RetrievedChunk] = []

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        for doc, metadata, distance in zip(documents, metadatas, distances):
            if metadata.get("course_id") != str(course_id):
                continue

            chunks.append(
                RetrievedChunk(
                    text=doc,
                    course_id=metadata.get("course_id", ""),
                    document_id=metadata.get("document_id", ""),
                    page_number=int(metadata.get("page_number", 0)),
                    chunk_index=int(metadata.get("chunk_index", 0)),
                    source_filename=metadata.get("source_filename", ""),
                    distance=distance,
                )
            )

        return chunks[:return_k]

    @staticmethod
    def format_context(chunks: list[RetrievedChunk]) -> str:
        """Format retrieved chunks into a context string for the LLM."""
        if not chunks:
            return "No relevant course material found."

        parts: list[str] = []

        for index, chunk in enumerate(chunks, start=1):
            parts.append(
                f"[Source {index}: {chunk.source_filename}, "
                f"page {chunk.page_number}]\n{chunk.text}"
            )

        return "\n\n".join(parts)
