"""FastAPI application entry point for Enterprise Wiki RAG."""

from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from wiki_rag.config import get_settings
from wiki_rag.logging_config import configure_logging, get_logger
from wiki_rag.service import RagService

configure_logging()
logger = get_logger(__name__)

app = FastAPI(title="Enterprise Wiki RAG", version="0.1.0")

_settings = get_settings()
_service = RagService(_settings)


class QueryRequest(BaseModel):
    """Request body for the ``/query`` endpoint."""

    question: str
    top_k: int | None = None


class QueryResponse(BaseModel):
    """Response body for the ``/query`` endpoint."""

    answer: str
    sources: list[str]


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness probe: returns ok as soon as the process is running."""
    return {"status": "ok"}


@app.get("/ready")
def ready() -> dict[str, str]:
    """Readiness probe: returns ready once a vector index is available."""
    status = "ready" if _service.is_ready() else "not-ready"
    return {"status": status}


@app.post("/query", response_model=QueryResponse)
def query(request: QueryRequest) -> QueryResponse:
    """Answer a question against the indexed wiki content, with citations."""
    result = _service.answer(request.question, top_k=request.top_k)
    return QueryResponse(answer=result.answer, sources=result.sources)
