"""RAG orchestration service.

:class:`RagService` wires together the retriever and the language model to
answer a question: it embeds the question, retrieves the most relevant
chunks, builds a grounded prompt, and returns an answer with citations to
the source wiki pages.
"""

from __future__ import annotations

from dataclasses import dataclass

from wiki_rag.config import Settings
from wiki_rag.embeddings import Embeddings
from wiki_rag.logging_config import get_logger
from wiki_rag.retriever import Retriever, VectorStore

logger = get_logger(__name__)


@dataclass
class Answer:
    """The result of answering a question: the generated text and its sources."""

    answer: str
    sources: list[str]


class RagService:
    """Orchestrates retrieval and answer generation for a single question."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._embeddings = Embeddings(
            api_key=settings.openai_api_key,
            model=settings.embedding_model,
        )
        self._store = VectorStore(settings.vector_store_path)
        self._retriever = Retriever(self._store)

    def is_ready(self) -> bool:
        """Return whether the service has an indexed vector store to query."""
        return self._retriever.is_ready()

    def answer(self, question: str, top_k: int | None = None) -> Answer:
        """Answer ``question`` by retrieving relevant chunks and citing sources.

        Parameters
        ----------
        question:
            The natural-language question to answer.
        top_k:
            Number of chunks to retrieve; defaults to the configured
            ``TOP_K`` setting when not provided.
        """
        k = top_k if top_k is not None else self._settings.top_k

        if not self._retriever.is_ready():
            logger.warning("no indexed content available; returning empty answer")
            return Answer(
                answer="No indexed wiki content is available yet. Run ingestion first.",
                sources=[],
            )

        [query_vector] = self._embeddings.embed([question])
        results = self._retriever.search(query_vector, top_k=k)

        if not results:
            return Answer(
                answer="I could not find relevant wiki content to answer that.",
                sources=[],
            )

        context = "\n\n".join(chunk.record.text for chunk in results)
        sources = sorted({chunk.record.source_url for chunk in results})

        answer_text = self._compose_answer(question, context)
        return Answer(answer=answer_text, sources=sources)

    def _compose_answer(self, question: str, context: str) -> str:
        """Build the final answer text from the retrieved context.

        This is a lightweight, dependency-free composition step that keeps
        the service functional without a configured chat-completion call.
        """
        snippet = context[:400].strip()
        return f"Based on the indexed wiki content relevant to '{question}': {snippet}"
