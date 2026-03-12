# Components

## Component Map

```mermaid
graph LR
    subgraph "app/api"
        CHAT["chat.py<br/>POST /api/chat"]
        MOCK_ERP["mock_erp.py<br/>GET /erp/po, /erp/vendor,<br/>/org/approver_chain"]
    end

    subgraph "app/rag"
        AGENT["agent.py<br/>CopilotAgent"]
        RETRIEVER["retriever.py<br/>RoleFilteredRetriever"]
        TOOLS["tools.py<br/>get_tools() factory"]
        INGESTION["ingestion.py<br/>load, chunk, embed, store"]
        PROMPTS["prompts.py<br/>SYSTEM_PROMPT, BASIC_RAG_PROMPT"]
    end

    subgraph "app/models"
        SCHEMAS["schemas.py<br/>Pydantic models"]
    end

    subgraph "app/logging"
        LOGGER["logger.py<br/>setup_logging, log_request"]
    end

    subgraph "app"
        CONFIG["config.py<br/>Settings + get_settings()"]
        MAIN["main.py<br/>FastAPI app + lifespan"]
    end

    MAIN --> CHAT
    MAIN --> MOCK_ERP
    MAIN --> LOGGER
    CHAT --> AGENT
    CHAT --> SCHEMAS
    CHAT --> LOGGER
    AGENT --> RETRIEVER
    AGENT --> TOOLS
    AGENT --> PROMPTS
    TOOLS --> MOCK_ERP
    TOOLS --> RETRIEVER
    RETRIEVER --> CONFIG
    AGENT --> CONFIG
    INGESTION --> CONFIG
```

## Component Details

### `app/main.py` — Application Entry Point
- Creates FastAPI app with CORS, routers, and static file serving
- Lifespan event runs `_validate_startup()` to check API key and ChromaDB
- Calls `setup_logging()` at module level
- Serves `static/index.html` at `/` and mounts `static/` directory

### `app/config.py` — Configuration
- `Settings(BaseSettings)` — loads from `.env` with `pydantic-settings`
- `get_settings()` — `@lru_cache` singleton returning `Settings` instance
- Fields: `openai_api_key`, `openai_model`, `embedding_model`, `chroma_persist_dir`, `log_file`

### `app/api/chat.py` — Chat Endpoint
- `POST /api/chat` — accepts `ChatRequest`, returns `ChatResponse`
- Lazily initializes `CopilotAgent` singleton via `_get_chain()`
- Logs every request (success and error) via `log_request()`

### `app/api/mock_erp.py` — Mock ERP Endpoints
- Three GET endpoints: `/erp/po/{po_number}`, `/erp/vendor/{vendor_id}`, `/org/approver_chain?requestor=`
- Hardcoded dictionaries: 3 POs, 3 vendors, 3 approver chains
- Lookup functions (`lookup_po`, `lookup_vendor`, `lookup_approver_chain`) return JSON strings for LangChain tools
- HTTP endpoints return Pydantic models, 404 for unknown IDs

### `app/rag/agent.py` — LangChain Agent
- `CopilotAgent` — creates a LangGraph ReAct agent per request with role-specific tools
- `run(query, role)` → `{answer, citations, tools_used, latency_ms}`
- `_extract_tools_used()` — parses `AIMessage.tool_calls` and `ToolMessage` to build tool usage records
- `_extract_citations()` — matches `DOC-\d+` in answer against `ToolMessage` content from `policy_search`
- `CopilotChain` alias for backward compatibility

### `app/rag/retriever.py` — Role-Filtered Retriever
- `RoleFilteredRetriever` — wraps ChromaDB with OpenAI embeddings
- `retrieve(query, role, top_k)` — embeds query, filters by `role_{Role}: True`, returns chunks with metadata and similarity scores

### `app/rag/tools.py` — Tool Definitions
- `get_tools(role, retriever)` — factory returning 4 `StructuredTool` instances
- `policy_search` — closure binding `role` + `retriever`, returns formatted `[DOC-XXX, section]: content`
- `erp_po_lookup`, `erp_vendor_lookup`, `approver_chain_lookup` — wrap mock ERP lookup functions
- Each tool has a Pydantic `args_schema` for typed input

### `app/rag/ingestion.py` — Document Ingestion Pipeline
- `load_documents(docs_dir)` — parses YAML frontmatter from markdown files
- `is_malicious(metadata, content)` — detects prompt injection payloads (DOC-006)
- `chunk_document(content, metadata)` — splits by `##` headers, attaches boolean role metadata
- `ingest_documents(docs_dir, chroma_dir)` — orchestrates load → filter → chunk → embed → store

### `app/rag/prompts.py` — System Prompts
- `SYSTEM_PROMPT` — agent prompt with tool-usage guidance and anti-injection rules
- `BASIC_RAG_PROMPT` — context-based prompt (unused by agent, kept for compatibility)
- `format_context(chunks)` — formats retrieved chunks into numbered document blocks

### `app/models/schemas.py` — Data Models
- Request/response: `ChatRequest`, `ChatResponse`, `Citation`, `ToolUsage`
- ERP: `POData`, `VendorData`, `ApproverChain`, `RiskTier`
- Metadata: `DocumentMetadata`, `Role` enum
- Validators: query length (max 1000), role enum, risk_tier enum

### `app/logging/logger.py` — Structured Logging
- `setup_logging()` — configures dual handlers (stdout + file), idempotent
- `log_request(data)` — writes JSON record with timestamp, query, role, doc_ids, tools, latency, status
- INFO for success, ERROR for failures

### `scripts/ingest.py` — CLI Entry Point
- Argument parser for `--docs-dir` and `--chroma-dir`
- Validates paths and API key, calls `ingest_documents()`, prints summary

### `static/` — Chat UI
- `index.html` — semantic layout with header, role dropdown, chat area, textarea input
- `style.css` — modern styling with chat bubbles, citation blocks, loading animation, responsive
- `app.js` — vanilla JS: fetch API, render messages/citations/tool-usage, Enter to send, error handling
