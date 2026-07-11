"""ChromaDB persistent client for course document vectors."""

from uuid import UUID

import chromadb
from chromadb.api.models.Collection import Collection

from app.core.config import CHROMA_COLLECTION_NAME, CHROMA_PERSIST_DIR
from app.core.logger import logger


class ChromaClient:
    """Singleton-style wrapper around ChromaDB persistent client."""

    _instance: "ChromaClient | None" = None

    def __init__(self) -> None:
        self._client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
        self._collection: Collection | None = None
        logger.info(
            "ChromaDB initialized at %s, collection=%s",
            CHROMA_PERSIST_DIR,
            CHROMA_COLLECTION_NAME,
        )

    @classmethod
    def get_instance(cls) -> "ChromaClient":
        """Return shared ChromaClient instance."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @property
    def collection(self) -> Collection:
        """Get or create the course_documents collection."""
        if self._collection is None:
            self._collection = self._client.get_or_create_collection(
                name=CHROMA_COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )
        return self._collection

    def add_documents(
        self,
        ids: list[str],
        embeddings: list[list[float]],
        documents: list[str],
        metadatas: list[dict],
    ) -> None:
        """Add document chunks to the collection."""
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )

    def query(
        self,
        query_embedding: list[float],
        course_id: UUID,
        n_results: int = 6,
    ) -> dict:
        """
        Similarity search filtered by course_id.

        Only chunks belonging to the specified course are returned.
        """
        return self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where={"course_id": str(course_id)},
            include=["documents", "metadatas", "distances"],
        )

    def delete_by_document_id(self, document_id: UUID) -> None:
        """Remove all vectors associated with a document."""
        self.collection.delete(
            where={"document_id": str(document_id)},
        )
        logger.info("Deleted vectors for document_id=%s", document_id)

    def delete_by_course_id(self, course_id: UUID) -> None:
        """Remove all vectors associated with a course."""
        self.collection.delete(
            where={"course_id": str(course_id)},
        )
        logger.info("Deleted vectors for course_id=%s", course_id)
