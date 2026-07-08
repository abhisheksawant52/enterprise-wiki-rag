# Enterprise Wiki RAG

Retrieval-augmented generation over an enterprise wiki / Confluence: ingestion, chunking, embeddings, retrieval, and answers with citations.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/abhisheksawant52/enterprise-wiki-rag/actions/workflows/ci.yml/badge.svg)](https://github.com/abhisheksawant52/enterprise-wiki-rag/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue)
![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)

## Overview

Enterprise Wiki RAG turns a Confluence space into a queryable knowledge
base. It periodically ingests wiki pages, splits them into overlapping
chunks, embeds those chunks with an OpenAI embedding model, and stores the
resulting vectors in a lightweight JSON-backed index.

At query time, a FastAPI service embeds the incoming question, retrieves
the most similar chunks by cosine similarity, and returns a grounded
answer along with the source page URLs it drew from — so every answer is
traceable back to the wiki content it came from.

The project is intentionally dependency-light: it works end to end with
stub embeddings and no configured credentials, and upgrades transparently
to live Confluence and OpenAI calls once `CONFLUENCE_TOKEN` and
`OPENAI_API_KEY` are set.

## Architecture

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

Components:

- **ConfluenceClient** (`wiki_rag/confluence.py`) — pages through a
  Confluence space's content over HTTP using a lazily created `httpx`
  client.
- **Chunking** (`wiki_rag/chunking.py`) — pure functions that clean and
  split page text into overlapping chunks by `CHUNK_SIZE` / `CHUNK_OVERLAP`.
- **Embeddings** (`wiki_rag/embeddings.py`) — generates embeddings via the
  OpenAI API, with a deterministic stub fallback when unconfigured.
- **Retriever / VectorStore** (`wiki_rag/retriever.py`) — in-memory / JSON
  vector store with cosine-similarity search.
- **IngestionPipeline** (`wiki_rag/ingestion.py`) — fetch -> chunk -> embed
  -> persist.
- **RagService** (`wiki_rag/service.py`) — orchestrates retrieve -> prompt
  -> answer with citations.
- **API** (`wiki_rag/main.py`) — FastAPI app exposing `/health`, `/ready`,
  and `/query`.

## Features

- Confluence ingestion with paginated fetching of wiki content.
- Overlapping text chunking tuned for embedding context windows.
- Pluggable embeddings backend (OpenAI, with a deterministic offline stub).
- Cosine-similarity retrieval over a simple, inspectable JSON vector index.
- Answers with explicit source-page citations.
- Container image, Kubernetes manifests, CI, and pre-commit hooks out of
  the box.

## Tech Stack

- Python 3.11+ / FastAPI / Uvicorn
- Pydantic & pydantic-settings for typed configuration
- httpx for the Confluence client
- OpenAI SDK for embeddings
- NumPy for similarity scoring
- Docker (multi-stage) and Kubernetes manifests
- GitHub Actions CI, ruff, black, pre-commit

## Getting Started

### Prerequisites

- Python 3.11 or 3.12
- `make`
- (Optional) Docker, for containerized runs

### Install

```bash
make install
```

### Configure

```bash
cp .env.example .env
# edit .env with your Confluence and OpenAI credentials
```

### Run

```bash
make run
```

The API is now available at `http://localhost:8000`.

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "How do I request a VPN exception?"}'
```

## Project Structure

```
.
├── src/wiki_rag/
│   ├── __init__.py
│   ├── main.py            # FastAPI app: /health, /ready, /query
│   ├── config.py          # pydantic-settings configuration
│   ├── logging_config.py  # logging setup
│   ├── confluence.py      # ConfluenceClient
│   ├── chunking.py        # chunk_text, clean_text
│   ├── embeddings.py      # Embeddings (OpenAI-backed)
│   ├── retriever.py       # VectorStore, Retriever
│   ├── ingestion.py       # IngestionPipeline
│   └── service.py         # RagService
├── tests/
│   ├── test_health.py
│   └── test_service.py
├── docs/
│   ├── architecture.md
│   └── configuration.md
├── k8s/
│   ├── deployment.yaml
│   └── service.yaml
├── Dockerfile
├── Makefile
├── pyproject.toml
└── requirements.txt
```

## Configuration

Every setting is an environment variable (see `.env.example`); full
details are in [`docs/configuration.md`](docs/configuration.md).

| Variable | Default | Description |
|---|---|---|
| `CONFLUENCE_BASE_URL` | `https://example.atlassian.net/wiki` | Confluence base URL |
| `CONFLUENCE_TOKEN` | *(empty)* | Confluence API token |
| `CONFLUENCE_SPACE` | `ENG` | Confluence space key to ingest |
| `OPENAI_API_KEY` | *(empty)* | OpenAI API key for embeddings |
| `EMBEDDING_MODEL` | `text-embedding-3-small` | OpenAI embedding model |
| `VECTOR_STORE_PATH` | `./data/index.json` | Path to the persisted vector index |
| `CHUNK_SIZE` | `800` | Max characters per chunk |
| `CHUNK_OVERLAP` | `100` | Overlap between consecutive chunks |
| `TOP_K` | `5` | Default number of chunks retrieved per query |
| `LOG_LEVEL` | `INFO` | Root logging level |

## Deployment

### Docker

```bash
make docker
docker run --rm -p 8000:8000 --env-file .env enterprise-wiki-rag:latest
```

The image is a multi-stage, non-root build with a built-in `HEALTHCHECK`
against `/health` (see [`Dockerfile`](Dockerfile)).

### Kubernetes

```bash
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```

The Deployment runs as non-root with liveness (`/health`) and readiness
(`/ready`) probes and resource requests/limits; the Service exposes port
`80` -> `8000` as `enterprise-wiki-rag`.

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) for
setup, coding standards, and the PR process.

## Security

Please review [SECURITY.md](SECURITY.md) for our vulnerability disclosure
policy before reporting an issue.

## License

Released under the [MIT License](LICENSE).
