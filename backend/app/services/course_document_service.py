from uuid import UUID

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.background_tasks.ingestion_tasks import ingest_document_background
from app.models.course_document import CourseDocument
from app.models.enums import DocumentProcessingStatusEnum
from app.repositories.course_document_repository import CourseDocumentRepository
from app.repositories.course_repository import CourseRepository
from app.schemas.document.course_document_schema import (
    CourseDocumentListResponse,
    CourseDocumentResponse,
)
from app.services.cloudinary_service import CloudinaryService
from app.services.document_ingestion_service import DocumentIngestionService


class CourseDocumentService:
    """Business logic for instructor course document management."""

    @staticmethod
    async def upload_documents(
        db: AsyncSession,
        course_id: UUID,
        instructor_id: UUID,
        uploaded_by: UUID,
        files: list[UploadFile],
    ) -> CourseDocumentListResponse:
        """
        Upload one or more PDFs for a course and trigger background ingestion.

        Args:
            db: Database session.
            course_id: Target course.
            instructor_id: Owner instructor profile ID.
            uploaded_by: User ID of uploader.
            files: PDF files to upload.

        Returns:
            List of created document records.
        """
        if not files:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one PDF file is required.",
            )

        course = await CourseRepository.get_by_id(db=db, course_id=course_id)

        if not course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Course not found.",
            )

        if course.instructor_id != instructor_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not allowed to upload documents for this course.",
            )

        created: list[CourseDocument] = []

        for file in files:
            file_url, file_size_kb = await CloudinaryService.upload_document(
                file=file,
                course_id=course_id,
            )

            document = CourseDocument(
                course_id=course_id,
                uploaded_by=uploaded_by,
                file_name=file.filename or "document.pdf",
                file_url=file_url,
                file_size_kb=file_size_kb,
                processing_status=DocumentProcessingStatusEnum.PENDING,
                created_by=uploaded_by,
            )

            document = await CourseDocumentRepository.create(
                db=db,
                document=document,
            )
            created.append(document)

            ingest_document_background(document.document_id)

        return CourseDocumentListResponse(
            items=[CourseDocumentResponse.model_validate(doc) for doc in created],
        )

    @staticmethod
    async def list_documents(
        db: AsyncSession,
        course_id: UUID,
        instructor_id: UUID,
    ) -> CourseDocumentListResponse:
        """List all documents for a course."""
        course = await CourseRepository.get_by_id(db=db, course_id=course_id)

        if not course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Course not found.",
            )

        if course.instructor_id != instructor_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not allowed to view documents for this course.",
            )

        documents = await CourseDocumentRepository.get_by_course(
            db=db,
            course_id=course_id,
        )

        return CourseDocumentListResponse(
            items=[
                CourseDocumentResponse.model_validate(doc)
                for doc in documents
            ],
        )

    @staticmethod
    async def delete_document(
        db: AsyncSession,
        course_id: UUID,
        document_id: UUID,
        instructor_id: UUID,
        deleted_by: UUID,
    ) -> dict:
        """Delete a course document and its vectors."""
        course = await CourseRepository.get_by_id(db=db, course_id=course_id)

        if not course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Course not found.",
            )

        if course.instructor_id != instructor_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not allowed to delete documents for this course.",
            )

        document = await CourseDocumentRepository.get_by_id(
            db=db,
            document_id=document_id,
        )

        if not document or document.course_id != course_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found.",
            )

        await DocumentIngestionService.delete_document_vectors(document_id)
        await CourseDocumentRepository.soft_delete(
            db=db,
            document=document,
            deleted_by=deleted_by,
        )

        return {"message": "Document deleted successfully."}
