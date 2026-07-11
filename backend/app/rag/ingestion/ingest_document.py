"""Document ingestion pipeline entry point."""

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.document_ingestion_service import DocumentIngestionService


async def ingest_document(db: AsyncSession, document_id: UUID) -> None:
    """
    Run the full ingestion pipeline for a single document.

    Args:
        db: Async database session.
        document_id: CourseDocument ID to ingest.
    """
    await DocumentIngestionService.ingest_document(
        db=db,
        document_id=document_id,
    )
