import os
import uuid
from pathlib import Path
from fastapi import UploadFile, HTTPException
from uuid import UUID

"""
Storage Service

Handles local file saving, specifically for streaming large video uploads to disk safely.
"""

UPLOAD_DIR = "app/uploads/videos"
ALLOWED_EXTENSIONS = {".mp4", ".mov", ".webm"}
MAX_FILE_SIZE_BYTES = 500 * 1024 * 1024  # 500 MB
CHUNK_SIZE = 1024 * 1024  # 1 MB per chunk

async def save_video_file(video_file: UploadFile, lesson_id: UUID) -> tuple[str, int]:
    """
    Validates, streams to disk, and returns (relative_url_path, file_size_bytes).
    Raises HTTPException(400) on invalid type or oversized file.
    """
    # Prevent directory traversal attacks by securing the filename
    original_name = os.path.basename(video_file.filename or "")
    if not original_name or ".." in original_name:
        raise HTTPException(status_code=400, detail="Invalid file name.")

    # Ensure the file is of an accepted video format
    extension = Path(original_name).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Unsupported file type. Allowed types: mp4, mov, webm.")

    # Create the target directory if it doesn't already exist
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    saved_filename = f"{lesson_id}_{original_name}"
    saved_path = os.path.join(UPLOAD_DIR, saved_filename)

    total_size = 0
    try:
        # Stream the file to disk in chunks to avoid blowing up memory on large video files
        with open(saved_path, "wb") as out_file:
            while True:
                chunk = await video_file.read(CHUNK_SIZE)
                if not chunk:
                    break
                total_size += len(chunk)
                
                # Halt if the file exceeds the maximum allowed size (e.g. 500MB)
                if total_size > MAX_FILE_SIZE_BYTES:
                    out_file.close()
                    os.remove(saved_path)
                    raise HTTPException(status_code=400, detail="File too large. Maximum size is 500MB.")
                out_file.write(chunk)
    except HTTPException:
        # Re-raise HTTPExceptions (like file too large) directly
        raise
    except Exception:
        # If any unexpected error occurs, clean up the partially downloaded file to save space
        if os.path.exists(saved_path):
            os.remove(saved_path)
        raise HTTPException(status_code=500, detail="Failed to save uploaded file.")

    relative_url = f"/{UPLOAD_DIR}/{saved_filename}"
    return relative_url, total_size
