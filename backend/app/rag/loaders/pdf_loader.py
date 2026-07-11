"""PDF text extraction with per-page metadata."""

from dataclasses import dataclass
from io import BytesIO

from pypdf import PdfReader

from app.core.logger import logger


@dataclass
class PDFPage:
    """Extracted text for a single PDF page."""

    page_number: int
    text: str


class PDFLoader:
    """Load and extract text from PDF byte content."""

    @staticmethod
    def load_from_bytes(content: bytes) -> list[PDFPage]:
        """
        Extract text from PDF bytes, returning one entry per page.

        Args:
            content: Raw PDF file bytes.

        Returns:
            List of PDFPage objects with 1-based page numbers.
        """
        pages: list[PDFPage] = []

        try:
            reader = PdfReader(BytesIO(content))

            for index, page in enumerate(reader.pages, start=1):
                text = page.extract_text() or ""
                text = text.strip()

                if text:
                    pages.append(PDFPage(page_number=index, text=text))

        except Exception as exc:
            logger.error("Failed to extract text from PDF: %s", exc)
            raise ValueError(f"Invalid or corrupted PDF file: {exc}") from exc

        if not pages:
            raise ValueError("No extractable text found in PDF.")

        return pages
