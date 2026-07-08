"""Embedding generation backed by the OpenAI API.

The OpenAI client is constructed lazily so importing this module or
instantiating :class:`Embeddings` never makes a network call or requires
an API key to be present.
"""

from __future__ import annotations

import hashlib

from openai import OpenAI

from wiki_rag.logging_config import get_logger

logger = get_logger(__name__)

_STUB_DIMENSIONS = 8


class Embeddings:
    """Generates vector embeddings for text using an OpenAI embedding model."""

    def __init__(self, api_key: str, model: str) -> None:
        self._api_key = api_key
        self._model = model
        self._client: OpenAI | None = None

    @property
    def client(self) -> OpenAI:
        """Return the lazily constructed OpenAI client."""
        if self._client is None:
            self._client = OpenAI(api_key=self._api_key or None)
        return self._client

    def is_configured(self) -> bool:
        """Return whether an API key has been provided."""
        return bool(self._api_key)

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Return one embedding vector per input text.

        Falls back to a deterministic stub embedding when no API key is
        configured, so ingestion and retrieval remain exercisable without
        live credentials.
        """
        if not texts:
            return []
        if not self.is_configured():
            logger.warning("OPENAI_API_KEY not set; returning stub embeddings")
            return [self._stub_embedding(text) for text in texts]

        response = self.client.embeddings.create(model=self._model, input=texts)
        return [item.embedding for item in response.data]

    @staticmethod
    def _stub_embedding(text: str) -> list[float]:
        """Derive a small, deterministic pseudo-embedding from a text hash."""
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        return [byte / 255.0 for byte in digest[:_STUB_DIMENSIONS]]
