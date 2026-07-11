from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.course_document import CourseDocument


class CourseDocumentRepository:

    @staticmethod
    async def create(
        db: AsyncSession,
        document: CourseDocument,
    ) -> CourseDocument:
        """Create a new course document record."""
        db.add(document)
        await db.commit()
        await db.refresh(document)
        return document

    @staticmethod
    async def get_by_id(
        db: AsyncSession,
        document_id: UUID,
    ) -> CourseDocument | None:
        """Get a document by ID."""
        stmt = select(CourseDocument).where(
            CourseDocument.document_id == document_id,
            CourseDocument.is_deleted.is_(False),
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_course(
        db: AsyncSession,
        course_id: UUID,
    ) -> list[CourseDocument]:
        """List all documents for a course."""
        stmt = (
            select(CourseDocument)
            .where(
                CourseDocument.course_id == course_id,
                CourseDocument.is_deleted.is_(False),
            )
            .order_by(CourseDocument.created_at.desc())
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def update(
        db: AsyncSession,
        document: CourseDocument,
    ) -> CourseDocument:
        """Persist document updates."""
        await db.commit()
        await db.refresh(document)
        return document

    @staticmethod
    async def soft_delete(
        db: AsyncSession,
        document: CourseDocument,
        deleted_by: UUID,
    ) -> None:
        """Soft delete a course document."""
        document.is_deleted = True
        document.deleted_by = deleted_by
        document.deleted_at = datetime.now(timezone.utc)
        await db.commit()
