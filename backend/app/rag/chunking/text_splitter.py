"""Recursive character text splitter for document chunking."""

from dataclasses import dataclass


@dataclass
class TextChunk:
    """A text chunk with metadata for vector storage."""

    text: str
    chunk_index: int
    page_number: int


class RecursiveCharacterTextSplitter:
    """
    Split text recursively using a hierarchy of separators.
    Produces variable-length chunks rather than fixed-size blocks.
    """

    def __init__(
        self,
        chunk_size: int = 800,
        chunk_overlap: int = 150,
        separators: list[str] | None = None,
    ) -> None:
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.separators = separators or ["\n\n", "\n", ". ", " ", ""]

    def split_text(self, text: str) -> list[str]:
        """Split a single text string into overlapping chunks."""
        return self._split_text(text, self.separators)

    def split_pages(
        self,
        pages: list[tuple[int, str]],
    ) -> list[TextChunk]:
        """
        Split multiple pages into chunks while preserving page numbers.

        Args:
            pages: List of (page_number, text) tuples.

        Returns:
            List of TextChunk objects with global chunk indices.
        """
        chunks: list[TextChunk] = []
        chunk_index = 0

        for page_number, page_text in pages:
            page_chunks = self.split_text(page_text)

            for chunk_text in page_chunks:
                chunks.append(
                    TextChunk(
                        text=chunk_text,
                        chunk_index=chunk_index,
                        page_number=page_number,
                    )
                )
                chunk_index += 1

        return chunks

    def _split_text(self, text: str, separators: list[str]) -> list[str]:
        """Recursively split text using the best available separator."""
        final_chunks: list[str] = []

        separator = separators[-1]
        new_separators: list[str] = []

        for index, candidate in enumerate(separators):
            if candidate == "":
                separator = candidate
                break

            if candidate in text:
                separator = candidate
                new_separators = separators[index + 1 :]
                break

        splits = (
            list(text)
            if separator == ""
            else text.split(separator)
        )

        good_splits: list[str] = []

        for split in splits:
            if len(split) < self.chunk_size:
                good_splits.append(split)
                continue

            if not new_separators:
                good_splits.extend(self._split_text(split, [""]))
            else:
                good_splits.extend(self._split_text(split, new_separators))

        merged = self._merge_splits(good_splits, separator)
        final_chunks.extend(merged)

        return final_chunks

    def _merge_splits(self, splits: list[str], separator: str) -> list[str]:
        """Merge small splits into chunks respecting size and overlap."""
        chunks: list[str] = []
        current: list[str] = []
        current_length = 0

        for split in splits:
            split_length = len(split)

            if current_length + split_length + len(separator) > self.chunk_size:
                if current:
                    chunk_text = separator.join(current).strip()
                    if chunk_text:
                        chunks.append(chunk_text)

                while current_length > self.chunk_overlap and current:
                    current_length -= len(current[0]) + len(separator)
                    current.pop(0)

            current.append(split)
            current_length += split_length + len(separator)

        if current:
            chunk_text = separator.join(current).strip()
            if chunk_text:
                chunks.append(chunk_text)

        return chunks
