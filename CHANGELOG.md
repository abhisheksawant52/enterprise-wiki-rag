# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-07-08

### Added

- Initial FastAPI RAG service with `/health`, `/ready`, and `/query` endpoints.
- `confluence.py` lazy Confluence client for paging through wiki content over `httpx`.
- `chunking.py` pure functions to split page text into overlapping chunks.
- `embeddings.py` OpenAI-backed embedding generation.
- `retriever.py` in-memory/JSON vector store with cosine similarity search.
- `ingestion.py` pipeline: fetch wiki pages -> chunk -> embed -> persist to disk.
- `service.py` `RagService` orchestrating retrieval, prompting, and cited answers.
- Dockerfile, Kubernetes manifests, tests, and documentation.
- Open-source hygiene: LICENSE, CONTRIBUTING, SECURITY, CODE_OF_CONDUCT, CI, pre-commit.
