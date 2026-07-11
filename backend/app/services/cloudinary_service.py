import os
from uuid import UUID, uuid4

import cloudinary
import cloudinary.uploader
from fastapi import HTTPException, UploadFile, status

from app.core.config import (
    CLOUDINARY_API_KEY,
    CLOUDINARY_API_SECRET,
    CLOUDINARY_CLOUD_NAME,
    LOCAL_UPLOAD_DIR,
)

cloudinary.config(
    cloud_name=CLOUDINARY_CLOUD_NAME,
    api_key=CLOUDINARY_API_KEY,
    api_secret=CLOUDINARY_API_SECRET,
)

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}
ALLOWED_DOCUMENT_TYPES = {"application/pdf"}
MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024  # 5MB
MAX_DOCUMENT_SIZE_BYTES = 20 * 1024 * 1024  # 20MB


class CloudinaryService:

    @staticmethod
    async def upload_thumbnail(file: UploadFile) -> str:
        """
        Upload course thumbnail to Cloudinary.
        Returns the secure URL string.
        """

        if file.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid file type. Only JPEG, PNG, and WebP are allowed.",
            )

        contents = await file.read()

        if len(contents) > MAX_IMAGE_SIZE_BYTES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File size exceeds the 5MB limit.",
            )

        try:
            result = cloudinary.uploader.upload(
                contents,
                folder="elevate_skills/thumbnails",
                resource_type="image",
                transformation=[
                    {
                        "width": 1280,
                        "height": 720,
                        "crop": "fill",
                        "quality": "auto",
                    }
                ],
            )
            return result["secure_url"]

        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Cloudinary upload failed: {str(e)}",
            )

    @staticmethod
    async def upload_document(
        file: UploadFile,
        course_id: UUID,
    ) -> tuple[str, int]:
        """
        Save a course PDF document for RAG ingestion.

        Returns:
            Tuple of (file_url, file_size_kb).
        """
        if file.content_type not in ALLOWED_DOCUMENT_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid file type. Only PDF files are allowed.",
            )

        contents = await file.read()

        if len(contents) > MAX_DOCUMENT_SIZE_BYTES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File size exceeds the 20MB limit.",
            )

        file_size_kb = max(1, len(contents) // 1024)

        return CloudinaryService._save_local_document(
            contents=contents,
            course_id=course_id,
            filename=file.filename or "document.pdf",
        ), file_size_kb

    @staticmethod
    def _save_local_document(
        contents: bytes,
        course_id: UUID,
        filename: str,
    ) -> str:
        """Save document to local app/uploads/documents directory."""
        safe_name = os.path.basename(filename).replace(" ", "_")
        unique_name = f"{uuid4().hex}_{safe_name}"
        directory = os.path.join(LOCAL_UPLOAD_DIR, "documents", str(course_id))
        os.makedirs(directory, exist_ok=True)

        file_path = os.path.join(directory, unique_name)

        with open(file_path, "wb") as handle:
            handle.write(contents)

        return f"/uploads/documents/{course_id}/{unique_name}"
