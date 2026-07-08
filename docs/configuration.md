# Configuration

All configuration is provided via environment variables, optionally loaded
from a local `.env` file (see `.env.example`). Settings are parsed by
`wiki_rag.config.Settings`.

| Variable | Default | Description |
|---|---|---|
| `CONFLUENCE_BASE_URL` | `https://example.atlassian.net/wiki` | Base URL of the Confluence wiki instance. |
| `CONFLUENCE_TOKEN` | *(empty)* | API token used to authenticate against Confluence. |
| `CONFLUENCE_SPACE` | `ENG` | Confluence space key to ingest. |
| `OPENAI_API_KEY` | *(empty)* | API key for OpenAI embeddings. When empty, deterministic stub embeddings are used. |
| `EMBEDDING_MODEL` | `text-embedding-3-small` | OpenAI embedding model name. |
| `VECTOR_STORE_PATH` | `./data/index.json` | Filesystem path for the persisted vector index. |
| `CHUNK_SIZE` | `800` | Maximum characters per text chunk. |
| `CHUNK_OVERLAP` | `100` | Overlapping characters between consecutive chunks. |
| `TOP_K` | `5` | Number of chunks retrieved per query by default. |
| `LOG_LEVEL` | `INFO` | Root logging level (e.g. `DEBUG`, `INFO`, `WARNING`). |

## Local setup

```bash
cp .env.example .env
# edit .env with your Confluence and OpenAI credentials
```
