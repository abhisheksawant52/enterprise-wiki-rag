"""Ingestion pipeline: fetch wiki pages, chunk, embed, and persist.

Wires together :class:`~wiki_rag.confluence.ConfluenceClient`,
:mod:`wiki_rag.chunking`, and :class:`~wiki_rag.embeddings.Embeddings` to
build (or rebuild) the on-disk vector index consumed by
:class:`~wiki_rag.retriever.Retriever`.
"""

from __future__ import annotations

import uuid

from wiki_rag.chunking import chunk_text
from wiki_rag.confluence import ConfluenceClient
from wiki_rag.embeddings import Embeddings
from wiki_rag.logging_config import get_logger
from wiki_rag.retriever import VectorRecord, VectorStore

logger = get_logger(__name__)


class IngestionPipeline:
    """Fetches wiki content, chunks it, embeds it, and writes the vector store."""

    def __init__(
        self,
        confluence: ConfluenceClient,
        embeddings: Embeddings,
        store: VectorStore,
        chunk_size: int,
        chunk_overlap: int,
    ) -> None:
        self._confluence = confluence
        self._embeddings = embeddings
        self._store = store
        self._chunk_size = chunk_size
        self._chunk_overlap = chunk_overlap

    def run(self) -> int:
        """Run the full ingestion pipeline and return the number of chunks indexed."""
        pages = self._confluence.fetch_pages()
        logger.info("ingesting %d pages", len(pages))

        records: list[VectorRecord] = []
        for page in pages:
            chunks = chunk_text(
                page.body,
                chunk_size=self._chunk_size,
                chunk_overlap=self._chunk_overlap,
            )
            if not chunks:
                continue

            vectors = self._embeddings.embed([chunk.text for chunk in chunks])
            for chunk, vector in zip(chunks, vectors, strict=True):
                records.append(
                    VectorRecord(
                        id=str(uuid.uuid4()),
                        text=chunk.text,
                        source_title=page.title,
                        source_url=page.url,
                        embedding=vector,
                    )
                )

        self._store.save(records)
        logger.info("ingestion complete: %d chunks indexed", len(records))
        return len(records)
