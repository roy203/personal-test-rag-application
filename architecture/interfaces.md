# Interfaces and APIs

## API Endpoints

```mermaid
graph LR
    subgraph "Public API"
        A["POST /api/chat"]
        B["GET /health"]
        C["GET /"]
    end

    subgraph "Mock ERP API"
        D["GET /erp/po/{po_number}"]
        E["GET /erp/vendor/{vendor_id}"]
        F["GET /org/approver_chain?requestor="]
    end
```

## REST API Reference

### `POST /api/chat`

Primary endpoint. Accepts a user query and role, returns an agent-generated answer with citations and tool usage.

**Request** (`ChatRequest`):
```json
{
  "query": "Who needs to approve PO-10481?",
  "role": "Procurement"
}
```

**Response** (`ChatResponse`):
```json
{
  "answer": "Based on PO-10481 for $87,500...",
  "citations": [
    {"doc_id": "DOC-001", "title": "Approval Thresholds", "section": "Approval Thresholds", "excerpt": "..."}
  ],
  "tools_used": [
    {"tool": "erp_po_lookup", "params": {"po_number": "PO-10481"}, "fields_used": ["po_number", "amount_usd", ...]}
  ],
  "latency_ms": 4500
}
```

**Validation**:
- `query`: non-empty, max 1000 characters
- `role`: one of `Employee`, `Procurement`, `Finance`, `Legal`
- Invalid role → 422; empty/long query → 422; server error → 500

### `GET /health`
Returns `{"status": "ok"}`. No auth required.

### `GET /`
Serves `static/index.html`.

### `GET /erp/po/{po_number}`
Returns `POData` for known PO numbers (`PO-10481`, `PO-20392`, `PO-30100`). 404 for unknown.

### `GET /erp/vendor/{vendor_id}`
Returns `VendorData` for known vendor IDs (`V-201`, `V-302`, `V-415`). 404 for unknown.

### `GET /org/approver_chain?requestor={name}`
Returns `ApproverChain` for known names (`Jane Kim`, `Alex Rivera`, `Sam Patel`). 404 for unknown.

## Internal Interfaces

### `CopilotAgent.run(query: str, role: str) → dict`
Core agent interface. Returns `{answer, citations, tools_used, latency_ms}`.

### `RoleFilteredRetriever.retrieve(query: str, role: str, top_k: int) → list[dict]`
Embedding-based similarity search with role-based filtering. Each result dict contains: `content`, `doc_id`, `title`, `section`, `classification`, `score`.

### `get_tools(role: str, retriever) → list[StructuredTool]`
Factory that returns 4 LangChain tools configured for the given role. The `policy_search` tool's closure captures the role for filtering.

### `ingest_documents(docs_dir: str, chroma_persist_dir: str) → dict`
Orchestrates the full ingestion pipeline. Returns `{ingested, excluded, chunks, per_doc}`.

### `log_request(data: dict) → None`
Writes a structured JSON log entry. Fields: `timestamp`, `query`, `role`, `retrieved_doc_ids`, `tools_called`, `latency_ms`, `status`, optional `error`.

## LangChain Tool Interfaces

| Tool Name | Input Schema | Returns |
|-----------|-------------|---------|
| `erp_po_lookup` | `POLookupInput(po_number)` | JSON string with PO fields or error |
| `erp_vendor_lookup` | `VendorLookupInput(vendor_id)` | JSON string with vendor fields or error |
| `approver_chain_lookup` | `ApproverChainInput(requestor)` | JSON string with approval hierarchy or error |
| `policy_search` | `PolicySearchInput(query)` | Formatted `[DOC-XXX, section]: content` blocks |
