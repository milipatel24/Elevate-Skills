"""Embedding model wrapper with local caching."""

import asyncio
from functools import lru_cache

from sentence_transformers import SentenceTransformer

from app.core.config import EMBEDDING_MODEL_NAME
from app.core.logger import logger


@lru_cache(maxsize=1)
def _load_model(model_name: str) -> SentenceTransformer:
    """Load and cache the sentence-transformers model locally."""
    logger.info("Loading embedding model: %s", model_name)
    return SentenceTransformer(model_name)


class EmbeddingModel:
    """Generate text embeddings using sentence-transformers."""

    def __init__(self, model_name: str = EMBEDDING_MODEL_NAME) -> None:
        self.model_name = model_name
        self._model: SentenceTransformer | None = None

    @property
    def model(self) -> SentenceTransformer:
        """Lazy-load the embedding model."""
        if self._model is None:
            self._model = _load_model(self.model_name)
        return self._model

    def encode(self, texts: list[str]) -> list[list[float]]:
        """
        Generate embeddings for a list of texts.

        Args:
            texts: Input strings to embed.

        Returns:
            List of embedding vectors.
        """
        if not texts:
            return []

        embeddings = self.model.encode(
            texts,
            show_progress_bar=False,
            convert_to_numpy=True,
        )

        return embeddings.tolist()

    async def encode_async(self, texts: list[str]) -> list[list[float]]:
        """Async wrapper for embedding generation."""
        return await asyncio.to_thread(self.encode, texts)
