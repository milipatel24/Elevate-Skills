import asyncio
from uuid import UUID

from app.core.logger import logger
from app.db.session import SessionLocal
from app.rag.ingestion.ingest_document import ingest_document


async def ingest_document_task(document_id: UUID) -> None:
    """Background task to ingest a single course document."""
    async with SessionLocal() as db:
        try:
            await ingest_document(db=db, document_id=document_id)
        except Exception as exc:
            logger.error(
                "Background ingestion failed for document %s: %s",
                document_id,
                exc,
            )


def ingest_document_background(document_id: UUID) -> None:
    """Schedule document ingestion as a background asyncio task."""
    asyncio.create_task(ingest_document_task(document_id))
