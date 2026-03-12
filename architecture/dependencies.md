# Dependencies

## Runtime Dependencies

| Package | Purpose | Used By |
|---------|---------|---------|
| `fastapi` | Web framework, routing, validation | `app/main.py`, `app/api/*` |
| `uvicorn[standard]` | ASGI server | Entry point for running the app |
| `langchain` | Agent framework, tool abstractions | `app/rag/agent.py`, `app/rag/tools.py` |
| `langchain-openai` | OpenAI LLM and embedding wrappers | `app/rag/agent.py`, `app/rag/retriever.py`, `app/rag/ingestion.py` |
| `langchain-community` | Community integrations | Transitive dependency |
| `langgraph` | ReAct agent (`create_react_agent`) | `app/rag/agent.py` |
| `chromadb` | Vector database (persistent) | `app/rag/retriever.py`, `app/rag/ingestion.py`, `app/main.py` |
| `python-dotenv` | `.env` file loading | Transitive via pydantic-settings |
| `pydantic` | Data validation and serialization | `app/models/schemas.py`, `app/rag/tools.py` |
| `pydantic-settings` | Settings from environment | `app/config.py` |
| `httpx` | HTTP client (FastAPI TestClient dep) | Tests |
| `pyyaml` | YAML parsing | Transitive via frontmatter |
| `python-frontmatter` | Markdown frontmatter parsing | `app/rag/ingestion.py` |

## Dev Dependencies

| Package | Purpose |
|---------|---------|
| `pytest` | Test runner |
| `pytest-asyncio` | Async test support |
| `httpx` | FastAPI TestClient transport |

## External Services

| Service | Usage | Required |
|---------|-------|----------|
| OpenAI API | Chat completions (`gpt-4o-mini`) and embeddings (`text-embedding-3-small`) | Yes — set `OPENAI_API_KEY` in `.env` |

## Dependency Graph

```mermaid
graph TD
    subgraph "Application"
        MAIN[app/main.py]
        CHAT[app/api/chat.py]
        AGENT[app/rag/agent.py]
        RETRIEVER[app/rag/retriever.py]
        INGESTION[app/rag/ingestion.py]
        TOOLS[app/rag/tools.py]
        SCHEMAS[app/models/schemas.py]
        CONFIG[app/config.py]
        LOGGER[app/logging/logger.py]
    end

    subgraph "External Packages"
        FASTAPI[fastapi]
        LANGCHAIN[langchain]
        LANGCHAIN_OPENAI[langchain-openai]
        LANGGRAPH[langgraph]
        CHROMADB[chromadb]
        PYDANTIC[pydantic + pydantic-settings]
        FRONTMATTER[python-frontmatter]
    end

    subgraph "External Services"
        OPENAI_API[OpenAI API]
    end

    MAIN --> FASTAPI
    CHAT --> FASTAPI
    AGENT --> LANGGRAPH
    AGENT --> LANGCHAIN_OPENAI
    TOOLS --> LANGCHAIN
    RETRIEVER --> CHROMADB
    RETRIEVER --> LANGCHAIN_OPENAI
    INGESTION --> CHROMADB
    INGESTION --> LANGCHAIN_OPENAI
    INGESTION --> FRONTMATTER
    SCHEMAS --> PYDANTIC
    CONFIG --> PYDANTIC
    LANGCHAIN_OPENAI --> OPENAI_API
```

## Python Version

- **Required**: Python 3.10+
- **Pinned**: `3.10.17` in `.python-version`
