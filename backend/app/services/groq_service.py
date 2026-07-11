import asyncio

from fastapi import HTTPException, status
from groq import Groq

from app.core.config import (
    GROQ_API_KEY,
    GROQ_MAX_TOKENS,
    GROQ_MODEL,
    GROQ_TEMPERATURE,
)
from app.core.logger import logger


class GroqService:
    """Groq LLM client for generating tutor responses."""

    def __init__(self) -> None:
        self.model = GROQ_MODEL
        self.temperature = GROQ_TEMPERATURE
        self.max_tokens = GROQ_MAX_TOKENS
        self._client: Groq | None = None

    @property
    def client(self) -> Groq:
        """Lazy-init Groq client."""
        if not GROQ_API_KEY:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Groq API is not configured.",
            )
        if self._client is None:
            self._client = Groq(api_key=GROQ_API_KEY)
        return self._client

    def _generate_sync(self, messages: list[dict[str, str]]) -> str:
        """Synchronous Groq completion call."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
            return response.choices[0].message.content or ""
        except Exception as exc:
            logger.error("Groq API error: %s", exc)
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Failed to generate AI response.",
            ) from exc

    async def generate(self, messages: list[dict[str, str]]) -> str:
        """
        Generate a completion from Groq asynchronously.

        Args:
            messages: OpenAI-style message list with role and content.

        Returns:
            Generated assistant text.
        """
        return await asyncio.to_thread(self._generate_sync, messages)
