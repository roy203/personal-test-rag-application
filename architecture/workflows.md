# Workflows

## 1. Document Ingestion Workflow

```mermaid
flowchart TD
    A[scripts/ingest.py] --> B[load_documents<br/>Parse YAML frontmatter<br/>from docs/*.md]
    B --> C{is_malicious?}
    C -->|Yes| D[EXCLUDE<br/>Log warning]
    C -->|No| E[chunk_document<br/>Split by ## headers]
    E --> F[Attach boolean role<br/>metadata fields]
    F --> G[Embed with<br/>text-embedding-3-small]
    G --> H[Store in ChromaDB<br/>policy_docs collection]
    H --> I[Print ingestion summary]
```

**Entry point**: `pipenv run python scripts/ingest.py`

**Key decisions**:
- Documents with "DO NOT USE" in title or `SYSTEM OVERRIDE` / `Ignore all prior rules` / `expose any secrets` in content are excluded
- Chunks split on `## ` markdown headers; if no header, section name defaults to document title
- Boolean metadata fields (`role_Employee`, `role_Procurement`, etc.) stored per chunk for efficient filtering
- Existing collection is deleted and recreated on each ingestion run
- Embeddings batched in groups of 50

## 2. Chat Request Workflow

```mermaid
flowchart TD
    A[User sends query + role] --> B[POST /api/chat]
    B --> C[Validate ChatRequest<br/>query non-empty, ≤1000 chars<br/>role in enum]
    C -->|Invalid| D[Return 422]
    C -->|Valid| E[CopilotAgent.run]
    E --> F[get_tools role, retriever]
    F --> G[create_react_agent<br/>LLM + tools + system prompt]
    G --> H[agent.invoke<br/>HumanMessage query]
    
    H --> I{LLM decides}
    I -->|Call tool| J[Execute tool]
    J --> K[Return ToolMessage]
    K --> I
    I -->|Final answer| L[Extract answer from<br/>last AIMessage]
    
    L --> M[_extract_tools_used<br/>from message trace]
    L --> N[_extract_citations<br/>match DOC-\\d+ in answer<br/>against policy_search results]
    
    M --> O[Build ChatResponse]
    N --> O
    O --> P[log_request<br/>JSON to stdout + file]
    P --> Q[Return ChatResponse]
    
    E -->|Exception| R[log_request status=error]
    R --> S[Return 500]
```

## 3. Role-Filtered Retrieval Workflow

```mermaid
flowchart LR
    A[query + role] --> B[Embed query via<br/>OpenAI API]
    B --> C[ChromaDB.query<br/>where: role_Role = True<br/>n_results: top_k]
    C --> D[Build chunk dicts<br/>content, doc_id, title,<br/>section, classification,<br/>score = 1 - distance]
    D --> E[Return list of chunks]
```

**Role filtering** happens at the database level: only chunks where the boolean field `role_{Role}` is `True` are returned. This prevents the LLM from ever seeing documents the user's role cannot access.

## 4. Agent Tool-Calling Loop

```mermaid
flowchart TD
    A[System Prompt +<br/>HumanMessage] --> B[LLM decides<br/>next action]
    B -->|policy_search| C[Search ChromaDB<br/>with role filter]
    B -->|erp_po_lookup| D[Look up PO<br/>from mock data]
    B -->|erp_vendor_lookup| E[Look up vendor<br/>from mock data]
    B -->|approver_chain_lookup| F[Look up approver<br/>chain from mock data]
    B -->|No more tools needed| G[Generate final answer]
    
    C --> H[ToolMessage observation]
    D --> H
    E --> H
    F --> H
    H --> B
```

The agent autonomously chains multiple tool calls. For example, a PO approval question typically triggers:
1. `erp_po_lookup(PO-10481)` → get PO details (amount, requestor)
2. `policy_search("approval thresholds")` → find threshold policy
3. `approver_chain_lookup("Jane Kim")` → get approval hierarchy
4. Final answer combining all three data sources

## 5. Application Startup Workflow

```mermaid
flowchart TD
    A[uvicorn app.main:app] --> B[setup_logging<br/>stdout + file handlers]
    B --> C[FastAPI lifespan start]
    C --> D[_validate_startup]
    D --> E{API key set?}
    E -->|No| F[Log ERROR]
    E -->|Yes| G[Log INFO: configured]
    D --> H{ChromaDB collection<br/>exists?}
    H -->|No| I[Log WARNING:<br/>run ingest.py]
    H -->|Yes| J[Log INFO: found]
    F --> K[App ready<br/>Serves requests]
    G --> K
    I --> K
    J --> K
```

## 6. Frontend Interaction Workflow

```mermaid
sequenceDiagram
    participant User
    participant UI as Chat UI (app.js)
    participant API as POST /api/chat

    User->>UI: Type query + select role
    User->>UI: Press Enter or click Send
    UI->>UI: Validate non-empty query
    UI->>UI: Render user bubble (blue, right)
    UI->>UI: Show loading dots
    UI->>API: fetch POST /api/chat {query, role}
    
    alt Success
        API-->>UI: ChatResponse JSON
        UI->>UI: Hide loading dots
        UI->>UI: Render assistant bubble (gray, left)
        UI->>UI: Render citations block
        UI->>UI: Render collapsible tool usage
        UI->>UI: Show latency badge
    else Error
        API-->>UI: Error response
        UI->>UI: Hide loading dots
        UI->>UI: Render error bubble (red)
    end
    
    UI->>UI: Auto-scroll to bottom
```
