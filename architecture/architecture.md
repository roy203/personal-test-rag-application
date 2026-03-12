# System Architecture

## High-Level Architecture

```mermaid
graph TB
    subgraph Frontend
        UI[Chat UI<br/>index.html + app.js]
    end

    subgraph FastAPI["FastAPI Application"]
        MAIN[main.py<br/>Lifespan + Static Files]
        CHAT[POST /api/chat<br/>chat.py]
        ERP_API[Mock ERP Endpoints<br/>mock_erp.py]
        HEALTH[GET /health]
    end

    subgraph Agent["LangChain Agent"]
        AGENT[CopilotAgent<br/>agent.py]
        PROMPT[System Prompt<br/>prompts.py]
    end

    subgraph Tools
        T1[policy_search]
        T2[erp_po_lookup]
        T3[erp_vendor_lookup]
        T4[approver_chain_lookup]
    end

    subgraph Storage
        CHROMA[(ChromaDB<br/>policy_docs)]
        MOCK_DATA[Mock ERP Data<br/>Hardcoded dicts]
    end

    subgraph External
        OPENAI[OpenAI API<br/>gpt-4o-mini<br/>text-embedding-3-small]
    end

    subgraph Observability
        LOGGER[Structured Logger<br/>logger.py]
        LOGFILE[logs/copilot.log]
    end

    UI -->|fetch POST /api/chat| CHAT
    CHAT --> AGENT
    AGENT --> PROMPT
    AGENT -->|create_react_agent| T1 & T2 & T3 & T4
    T1 -->|RoleFilteredRetriever| CHROMA
    T2 & T3 & T4 --> MOCK_DATA
    CHROMA -->|embed_query| OPENAI
    AGENT -->|ChatOpenAI| OPENAI
    CHAT --> LOGGER
    LOGGER --> LOGFILE
    ERP_API --> MOCK_DATA
```

## Request Flow

```mermaid
sequenceDiagram
    participant U as Chat UI
    participant C as POST /api/chat
    participant A as CopilotAgent
    participant LLM as OpenAI gpt-4o-mini
    participant T as Tools
    participant DB as ChromaDB
    participant L as Logger

    U->>C: {query, role}
    C->>A: agent.run(query, role)
    A->>A: get_tools(role, retriever)
    A->>LLM: HumanMessage(query) + system prompt
    
    loop Agent decides which tools to call
        LLM-->>A: ToolCall(name, args)
        A->>T: invoke tool
        alt policy_search
            T->>DB: query(embedding, role_filter)
            DB-->>T: chunks
        else ERP lookup
            T-->>T: lookup from hardcoded data
        end
        T-->>A: observation (JSON string)
        A->>LLM: ToolMessage(observation)
    end
    
    LLM-->>A: Final AIMessage(answer)
    A-->>C: {answer, citations, tools_used, latency_ms}
    C->>L: log_request(structured record)
    C-->>U: ChatResponse JSON
```

## Design Patterns

- **ReAct Agent**: LangGraph `create_react_agent` — LLM autonomously decides tool calls in a loop until it has enough information to answer
- **Role-Based Access Control**: Boolean metadata fields (`role_Employee`, `role_Procurement`, etc.) in ChromaDB, filtered at query time via `where` clause
- **Singleton Lazy Init**: `CopilotAgent` instance is lazily created on first request via `_get_chain()`
- **Prompt Injection Defense**: Two-layer — (1) malicious documents excluded at ingestion, (2) system prompt instructs LLM to treat content as data
- **Structured Logging**: JSON records to both stdout and file, capturing query, role, doc_ids, tools, latency, and status
- **Lifespan Events**: FastAPI `lifespan` context manager validates API key and ChromaDB collection at startup
