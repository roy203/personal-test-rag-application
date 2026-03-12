# AGENTS.md — Ops Policy & Procurement Copilot

> Navigation guide for AI coding assistants working in this repository.

## Table of Contents

- [Directory Overview](#directory-overview) — where things live
- [Component Map](#component-map) — how subsystems connect
- [Key Entry Points](#key-entry-points) — where to start for common tasks
- [Repo-Specific Patterns](#repo-specific-patterns) — deviations from defaults
- [Tools and Scripts](#tools-and-scripts) — repo-specific tooling
- [Config and CI](#config-and-ci) — discoverable from config files
- [Detailed Documentation](#detailed-documentation) — link to full docs
- [Custom Instructions](#custom-instructions) — human/agent-maintained conventions

## Directory Overview

```
app/                    # Application source code
├── api/
│   ├── chat.py         # POST /api/chat — main endpoint
│   └── mock_erp.py     # Mock ERP endpoints + lookup functions for tools
├── logging/
│   └── logger.py       # Structured JSON logging (stdout + file)
├── models/
│   └── schemas.py      # All Pydantic models (request, response, ERP, enums)
├── rag/
│   ├── agent.py        # CopilotAgent — LangGraph ReAct agent with tools
│   ├── ingestion.py    # Document loading, chunking, embedding, storage
│   ├── prompts.py      # System prompts (SYSTEM_PROMPT, BASIC_RAG_PROMPT)
│   ├── retriever.py    # RoleFilteredRetriever — ChromaDB with role filtering
│   └── tools.py        # get_tools() factory — 4 LangChain StructuredTools
├── config.py           # Pydantic BaseSettings from .env
└── main.py             # FastAPI app, lifespan startup validation, routing
docs/                   # Policy document corpus (DOC-001 to DOC-006 markdown)
scripts/
└── ingest.py           # CLI: parse docs, chunk, embed, store in ChromaDB
static/                 # Vanilla frontend (index.html, style.css, app.js)
tests/                  # 65 tests across 13 files
architecture/           # Generated architecture documentation
```

## Component Map

```mermaid
graph TD
    UI[static/app.js] -->|fetch| CHAT[app/api/chat.py<br/>POST /api/chat]
    CHAT --> AGENT[app/rag/agent.py<br/>CopilotAgent]
    AGENT -->|create_react_agent| LLM[OpenAI gpt-4o-mini]
    AGENT --> TOOLS[app/rag/tools.py<br/>get_tools factory]
    TOOLS --> PS[policy_search<br/>→ RoleFilteredRetriever]
    TOOLS --> ERP[erp_po_lookup<br/>erp_vendor_lookup<br/>approver_chain_lookup<br/>→ mock_erp.py data]
    PS --> CHROMA[(ChromaDB)]
    CHAT --> LOG[app/logging/logger.py]
```

## Key Entry Points

| Task | Files to Modify |
|------|----------------|
| Change agent behavior or prompts | `app/rag/agent.py`, `app/rag/prompts.py` |
| Add a new tool | `app/rag/tools.py` (define tool + add to `get_tools` return list) |
| Add mock ERP data | `app/api/mock_erp.py` (add to dict + add lookup function) |
| Change data models / validation | `app/models/schemas.py` |
| Modify chat API response shape | `app/api/chat.py`, `app/models/schemas.py` |
| Add a new policy document | `docs/` (markdown with YAML frontmatter), then re-run `scripts/ingest.py` |
| Change role access rules | Update `allowed_roles` in doc frontmatter, re-ingest |
| Modify frontend | `static/index.html`, `static/style.css`, `static/app.js` |
| Add/change configuration | `app/config.py` (Settings class) |

## Repo-Specific Patterns

- **Agent per request**: `CopilotAgent.run()` creates a fresh `create_react_agent` on each call, binding role-specific tools. The LLM and retriever are reused across requests.
- **Role filtering via boolean metadata**: ChromaDB stores `role_Employee: true/false`, `role_Procurement: true/false`, etc. per chunk. Filtering uses `where={f"role_{role}": True}`. This was chosen over CSV `$contains` due to ChromaDB limitations.
- **Tool outputs are JSON strings**: ERP lookup tools return `json.dumps(dict)`. The agent parses these. `policy_search` returns formatted `[DOC-XXX, section]: content` blocks.
- **Citation extraction is post-hoc**: After the agent finishes, `_extract_citations()` matches `DOC-\d+` patterns in the answer against `ToolMessage` content from `policy_search` results.
- **Malicious document exclusion**: `is_malicious()` in `ingestion.py` checks for patterns like "SYSTEM OVERRIDE", "Ignore all prior rules", "DO NOT USE" in title. DOC-006 is excluded at ingestion time.
- **`CopilotChain` alias**: `agent.py` exports `CopilotChain = CopilotAgent` for backward compatibility. `chat.py` imports `CopilotChain`.
- **Lazy singleton agent**: `chat.py` uses `_get_chain()` to lazily initialize a single `CopilotAgent` instance.
- **`BASIC_RAG_PROMPT` is unused**: Only `SYSTEM_PROMPT` is used by the agent. The basic prompt exists for backward compat and tests.

## Tools and Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `scripts/ingest.py` | `pipenv run python scripts/ingest.py` | Ingest policy docs into ChromaDB |
| Run server | `pipenv run uvicorn app.main:app --reload` | Start FastAPI dev server on :8000 |
| Run all tests | `pipenv run pytest tests/ -v` | 65 tests (requires API key + ingested data) |
| Run unit tests only | `pipenv run pytest tests/test_config.py tests/test_schemas.py tests/test_ingestion.py tests/test_mock_erp.py tests/test_logger.py -v` | No API calls needed |

## Config and CI

- **Package management**: Pipenv (`Pipfile` + `Pipfile.lock`). All deps unpinned (`"*"`).
- **Python version**: 3.10.17 (`.python-version`)
- **Environment**: Single `.env` file with `OPENAI_API_KEY` (required). Other settings have defaults in `app/config.py`.
- **No CI/CD pipeline**: No GitHub Actions, no linter config, no pre-commit hooks.
- **No `.gitignore`**: Consider adding entries for `logs/`, `chroma_db/`, `.env`, `__pycache__/`.
- **Startup validation**: `app/main.py` lifespan checks for API key and ChromaDB collection, logs warnings.
- **Logging**: Structured JSON to `logs/copilot.log` + stdout. Setup in `app/logging/logger.py`.

## Detailed Documentation

Full architecture documentation is in the `architecture/` directory:

| File | Contents |
|------|----------|
| `architecture/index.md` | **Start here** — documentation index with navigation guide |
| `architecture/codebase_info.md` | Tech stack, config, test count |
| `architecture/architecture.md` | System diagrams, request flow, design patterns |
| `architecture/components.md` | Every module, class, and function described |
| `architecture/interfaces.md` | REST API reference, internal interfaces, tool schemas |
| `architecture/data_models.md` | Pydantic models, ChromaDB schema, corpus, mock data |
| `architecture/workflows.md` | Ingestion, chat request, retrieval, agent loop, startup, frontend flows |
| `architecture/dependencies.md` | Packages, external services, dependency graph |
| `architecture/review_notes.md` | Gaps, recommendations, review findings |

## Custom Instructions

<!-- This section is maintained by developers and agents during day-to-day work.
     It is NOT auto-generated by codebase-summary and MUST be preserved during refreshes.
     Add project-specific conventions, gotchas, and workflow requirements here. -->
