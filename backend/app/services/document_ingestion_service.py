import asyncio
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import (
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    LOCAL_UPLOAD_DIR,
    USE_LOCAL_STORAGE,
)
from app.core.logger import logger
from app.models.enums import DocumentProcessingStatusEnum
from app.rag.chunking.text_splitter import RecursiveCharacterTextSplitter
from app.rag.embeddings.embedding_model import EmbeddingModel
from app.rag.loaders.pdf_loader import PDFLoader
from app.rag.vectordb.chroma_client import ChromaClient
from app.repositories.course_document_repository import CourseDocumentRepository


class DocumentIngestionService:
    """Ingest course PDFs into ChromaDB vector store."""

    @staticmethod
    async def ingest_document(db: AsyncSession, document_id: UUID) -> None:
        """
        Run full ingestion pipeline for a single document.

        Pipeline: download PDF -> extract text -> chunk -> embed -> store in ChromaDB.

        Args:
            db: Async database session.
            document_id: CourseDocument to process.
        """
        document = await CourseDocumentRepository.get_by_id(
            db=db,
            document_id=document_id,
        )

        if not document:
            logger.error("Document not found for ingestion: %s", document_id)
            return

        document.processing_status = DocumentProcessingStatusEnum.PROCESSING
        await CourseDocumentRepository.update(db=db, document=document)

        try:
            pdf_bytes = await DocumentIngestionService._fetch_pdf(document.file_url)

            pages = PDFLoader.load_from_bytes(pdf_bytes)
            page_tuples = [(page.page_number, page.text) for page in pages]

            splitter = RecursiveCharacterTextSplitter(
                chunk_size=CHUNK_SIZE,
                chunk_overlap=CHUNK_OVERLAP,
            )
            chunks = splitter.split_pages(page_tuples)

            if not chunks:
                raise ValueError("No chunks generated from document.")

            texts = [chunk.text for chunk in chunks]
            embedding_model = EmbeddingModel()
            embeddings = await embedding_model.encode_async(texts)

            chroma = ChromaClient.get_instance()
            chroma.delete_by_document_id(document.document_id)

            ids: list[str] = []
            metadatas: list[dict] = []

            for chunk in chunks:
                chunk_id = f"{document.document_id}_{chunk.chunk_index}"
                ids.append(chunk_id)
                metadatas.append(
                    {
                        "course_id": str(document.course_id),
                        "document_id": str(document.document_id),
                        "page_number": chunk.page_number,
                        "chunk_index": chunk.chunk_index,
                        "source_filename": document.file_name,
                    }
                )

            chroma.add_documents(
                ids=ids,
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas,
            )

            document.processing_status = DocumentProcessingStatusEnum.READY
            document.processed_at = datetime.now(timezone.utc)
            await CourseDocumentRepository.update(db=db, document=document)

            logger.info(
                "Ingested document %s: %d chunks stored",
                document_id,
                len(chunks),
            )

        except Exception as exc:
            logger.error(
                "Ingestion failed for document %s: %s",
                document_id,
                exc,
            )
            document.processing_status = DocumentProcessingStatusEnum.FAILED
            await CourseDocumentRepository.update(db=db, document=document)

    @staticmethod
    async def delete_document_vectors(document_id: UUID) -> None:
        """Remove all vectors for a document from ChromaDB."""
        chroma = ChromaClient.get_instance()
        chroma.delete_by_document_id(document_id)

    @staticmethod
    async def delete_course_vectors(course_id: UUID) -> None:
        """Remove all vectors for a course from ChromaDB."""
        chroma = ChromaClient.get_instance()
        chroma.delete_by_course_id(course_id)

    @staticmethod
    async def _fetch_pdf(file_url: str) -> bytes:
        """Download or read PDF bytes from URL or local path."""
        if USE_LOCAL_STORAGE or file_url.startswith("/uploads"):
            local_path = DocumentIngestionService._resolve_local_path(file_url)

            if not local_path.exists():
                raise FileNotFoundError(f"Local PDF not found: {local_path}")

            return local_path.read_bytes()

        return await asyncio.to_thread(
            DocumentIngestionService._download_url,
            file_url,
        )

    @staticmethod
    def _download_url(file_url: str) -> bytes:
        """Download PDF bytes from a remote URL."""
        with urllib.request.urlopen(file_url, timeout=60) as response:
            return response.read()

    @staticmethod
    def _resolve_local_path(file_url: str) -> Path:
        """Resolve a stored file URL to a local filesystem path."""
        if file_url.startswith("/uploads"):
            return Path(LOCAL_UPLOAD_DIR) / file_url.removeprefix("/uploads/").lstrip("/")

        return Path(file_url)
