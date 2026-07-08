# Architecture

## Component overview

| Component | Module | Responsibility |
|---|---|---|
| Confluence client | `wiki_rag.confluence.ConfluenceClient` | Pages through a Confluence space over HTTP (`httpx`) and returns `WikiPage` objects. |
| Chunking | `wiki_rag.chunking` | Pure functions that clean and split page text into overlapping chunks. |
| Embeddings | `wiki_rag.embeddings.Embeddings` | Generates vector embeddings for text via the OpenAI API, with a deterministic stub fallback. |
| Vector store / Retriever | `wiki_rag.retriever` | Persists embedded chunks to a JSON file and performs cosine-similarity search. |
| Ingestion pipeline | `wiki_rag.ingestion.IngestionPipeline` | Orchestrates fetch -> chunk -> embed -> persist. |
| RAG service | `wiki_rag.service.RagService` | Orchestrates retrieve -> prompt -> answer with citations. |
| API | `wiki_rag.main` | FastAPI app exposing `/health`, `/ready`, and `/query`. |

## Request flow (`/query`)

1. Client sends `POST /query` with `{"question": "...", "top_k": 5}`.
2. `RagService.answer` embeds the question via `Embeddings`.
3. The embedded question is compared against every stored chunk vector in
   the `VectorStore` using cosine similarity (`Retriever.search`).
4. The top-k matching chunks are concatenated into a context window.
5. A grounded answer is composed and returned along with the deduplicated
   source page URLs for citation.

## Ingestion flow

1. `ConfluenceClient.fetch_pages` pages through `CONFLUENCE_SPACE` using the
   Confluence REST content API.
2. Each page's body is cleaned and split into overlapping chunks
   (`CHUNK_SIZE` / `CHUNK_OVERLAP`) by `wiki_rag.chunking.chunk_text`.
3. `Embeddings.embed` generates a vector per chunk using `EMBEDDING_MODEL`.
4. `IngestionPipeline` assembles `VectorRecord` entries (text, source title,
   source URL, embedding) and persists them via `VectorStore.save` to
   `VECTOR_STORE_PATH`.

```mermaid
flowchart LR
    subgraph Ingestion
        W[Confluence / wiki] --> C[ConfluenceClient]
        C --> CH[Chunking]
        CH --> E[Embeddings]
        E --> VS[(Vector store)]
    end

    subgraph Query
        U[User] --> API[FastAPI API]
        API --> R[Retriever]
        R --> VS
        R --> SVC[RagService]
        SVC --> ANS[Answer with citations]
    end
```
