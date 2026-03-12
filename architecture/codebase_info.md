# Codebase Information

## Project

- **Name**: Ops Policy & Procurement Copilot
- **Language**: Python 3.10
- **Framework**: FastAPI + LangChain + LangGraph
- **Package Manager**: Pipenv
- **Frontend**: Vanilla HTML/CSS/JS (no build tools)

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Web Framework | FastAPI | REST API and static file serving |
| LLM | OpenAI gpt-4o-mini | Chat completions and tool calling |
| Embeddings | OpenAI text-embedding-3-small | Document vectorization |
| Vector DB | ChromaDB (persistent) | Document storage and similarity search |
| Agent | LangGraph create_react_agent | Autonomous tool-calling agent |
| Tool Framework | LangChain StructuredTool | Typed tool definitions |
| Config | Pydantic BaseSettings | Environment-based configuration |
| Validation | Pydantic v2 | Request/response schemas |
| Logging | Python logging (dual handler) | Structured JSON logs to stdout + file |
| Testing | pytest | Unit, integration, E2E, security tests |
| Frontend | Vanilla JS + CSS | Single-page chat interface |

## Key Configuration

| Setting | Default | Source |
|---------|---------|--------|
| `OPENAI_API_KEY` | (required) | `.env` |
| `openai_model` | `gpt-4o-mini` | env / hardcoded |
| `embedding_model` | `text-embedding-3-small` | env / hardcoded |
| `chroma_persist_dir` | `./chroma_db` | env / hardcoded |
| `log_file` | `logs/copilot.log` | env / hardcoded |

## Test Suite

- **65 tests** across 13 test files
- Categories: unit, integration, E2E acceptance, security/prompt-injection
