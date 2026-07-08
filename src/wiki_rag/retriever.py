"""In-memory / JSON-backed vector store and retriever.

The vector store persists chunk records (text, source metadata, and
embedding vector) as a JSON file on disk and answers similarity queries
using cosine similarity. The store is loaded lazily on first access so
constructing a :class:`Retriever` never touches the filesystem.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

from wiki_rag.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class VectorRecord:
    """A single embedded chunk stored in the vector index."""

    id: str
    text: str
    source_title: str
    source_url: str
    embedding: list[float]


@dataclass
class RetrievedChunk:
    """A vector record returned from a similarity search, with its score."""

    record: VectorRecord
    score: float


class VectorStore:
    """A flat JSON-file-backed store of :class:`VectorRecord` entries."""

    def __init__(self, path: str) -> None:
        self._path = Path(path)
        self._records: list[VectorRecord] | None = None

    def _ensure_loaded(self) -> list[VectorRecord]:
        if self._records is None:
            self._records = self._load()
        return self._records

    def _load(self) -> list[VectorRecord]:
        if not self._path.exists():
            return []
        raw = json.loads(self._path.read_text(encoding="utf-8"))
        return [VectorRecord(**item) for item in raw]

    def save(self, records: list[VectorRecord]) -> None:
        """Persist ``records`` to disk, replacing the current index."""
        self._path.parent.mkdir(parents=True, exist_ok=True)
        payload = [asdict(record) for record in records]
        self._path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        self._records = records
        logger.info("persisted %d vector records to %s", len(records), self._path)

    def all(self) -> list[VectorRecord]:
        """Return all records currently in the store."""
        return list(self._ensure_loaded())

    def is_empty(self) -> bool:
        """Return whether the store has no records loaded or persisted."""
        return len(self._ensure_loaded()) == 0


class Retriever:
    """Performs cosine-similarity search over a :class:`VectorStore`."""

    def __init__(self, store: VectorStore) -> None:
        self._store = store

    def is_ready(self) -> bool:
        """Return whether the underlying vector store has any records."""
        return not self._store.is_empty()

    def search(self, query_embedding: list[float], top_k: int = 5) -> list[RetrievedChunk]:
        """Return the ``top_k`` most similar records to ``query_embedding``."""
        records = self._store.all()
        if not records:
            return []

        query = np.array(query_embedding, dtype=float)
        scored: list[RetrievedChunk] = []
        for record in records:
            score = self._cosine_similarity(query, np.array(record.embedding, dtype=float))
            scored.append(RetrievedChunk(record=record, score=score))

        scored.sort(key=lambda item: item.score, reverse=True)
        return scored[:top_k]

    @staticmethod
    def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
        """Return the cosine similarity between two vectors, safely handling zeros."""
        denom = np.linalg.norm(a) * np.linalg.norm(b)
        if denom == 0:
            return 0.0
        return float(np.dot(a, b) / denom)
