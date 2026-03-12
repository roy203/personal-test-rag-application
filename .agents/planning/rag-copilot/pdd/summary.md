# Project Summary: Ops Policy & Procurement Copilot

## Overview

An internal RAG-based web application that helps employees answer operational and procurement questions using retrieval-augmented generation over internal policy documents, combined with tool calls into mock ERP/procurement APIs. Answers are grounded with citations to policy docs or ERP fields.

## Artifacts Created

### Directory Structure
```
.agents/planning/rag-copilot/pdd/
├── rough-idea.md                          # Initial concept and acceptance criteria
├── idea-honing.md                         # 10 requirements clarification Q&As
├── research/                              # (skipped — well-known tech stack)
├── design/
│   └── detailed-design.md                 # Comprehensive design document
├── implementation/
│   └── plan.md                            # 8-step implementation plan with checklist
└── summary.md                             # This document
```

### Reference Material
```
.agents/planning/rag-copilot/resources/
└── internal_copilot.md                    # Original rough idea with full corpus details
```

## Technology Stack

| Component | Choice |
|-----------|--------|
| LLM | OpenAI gpt-4o-mini |
| Embeddings | text-embedding-3-small |
| Vector Store | ChromaDB (local persistence) |
| Backend | Python 3.10.17 + FastAPI |
| RAG Framework | LangChain |
| Frontend | Simple HTML/JS (served by FastAPI) |
| Dependencies | pipenv |
| Logging | Python logging (stdout + file) |

## Key Design Elements

- **RAG pipeline** with role-filtered ChromaDB retrieval (4 roles: Employee, Procurement, Finance, Legal)
- **LangChain agent** with 4 tools: policy_search, erp_po_lookup, erp_vendor_lookup, approver_chain_lookup
- **3 mock ERP endpoints** with hardcoded demo data (POs, vendors, approver chains)
- **6 policy documents** — DOC-006 excluded at ingestion (prompt injection defense)
- **Citation system** — policy answers cite doc_id + section; ERP answers cite fields used
- **Chat UI** with role dropdown, message bubbles, collapsible tool usage

## Implementation Plan (8 Steps)

1. **Project scaffolding** — FastAPI skeleton, config, Pydantic models
2. **Document corpus & ingestion** — Markdown docs with frontmatter, ChromaDB indexing, DOC-006 exclusion
3. **Role-filtered retrieval & policy Q&A** — ChromaDB metadata filtering, basic RAG chain with citations
4. **Mock ERP endpoints & tool definitions** — 3 REST endpoints, 4 LangChain tools
5. **LangChain agent** — Full agent with multi-step tool-augmented reasoning
6. **Chat UI** — HTML/JS frontend with role dropdown and citation display
7. **Request logging** — Structured logging (query, doc_ids, tools, latency)
8. **Integration & demo hardening** — E2E testing, edge cases, README, polish

## Acceptance Criteria

- [x] Design: Policy Q&A with citations to doc excerpts
- [x] Design: Tool-augmented PO queries (ERP + policy)
- [x] Design: Role filtering (Employee cannot access cui-ish docs)
- [x] Design: Basic logging (query, doc_ids, tools, latency)

## Next Steps

1. Review the detailed design: `pdd/design/detailed-design.md`
2. Review the implementation plan: `pdd/implementation/plan.md`
3. Generate code tasks from the implementation plan using the code-task-generator
4. Begin implementation following the plan checklist, step by step
