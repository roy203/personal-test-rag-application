# Documentation Index — Ops Policy & Procurement Copilot

> **For AI Assistants**: This file is the primary entry point for understanding the codebase. Read this first to determine which detailed documentation file to consult for a given question. Each section below summarizes a documentation file and describes when to use it.

## How to Use This Documentation

1. **Start here** — scan the table of contents to find the topic area relevant to your task
2. **Read the linked file** — each entry points to a detailed documentation file in this directory
3. **Cross-reference** — files reference each other; follow links when you need deeper context
4. **For code changes** — consult `components.md` first to locate the right module, then `interfaces.md` for API contracts

## Table of Contents

| File | Summary | Consult When... |
|------|---------|-----------------|
| [codebase_info.md](codebase_info.md) | Project metadata, tech stack, configuration defaults, test count | You need to understand the tech stack, runtime versions, or configuration |
| [architecture.md](architecture.md) | System architecture diagrams, request flow sequence, design patterns | You need to understand how components connect, the agent loop, or architectural decisions |
| [components.md](components.md) | Detailed description of every module, class, and function | You need to locate code, understand a specific module's responsibility, or make changes |
| [interfaces.md](interfaces.md) | REST API reference, internal interfaces, tool schemas | You need API contracts, endpoint specs, or tool input/output formats |
| [data_models.md](data_models.md) | Pydantic models, ChromaDB schema, policy corpus, mock ERP data | You need to understand data structures, validation rules, or the document corpus |
| [workflows.md](workflows.md) | Step-by-step flows: ingestion, chat request, retrieval, agent loop, startup, frontend | You need to understand a process end-to-end or debug a specific workflow |
| [dependencies.md](dependencies.md) | Package list, external services, dependency graph, Python version | You need to add/update dependencies or understand external service requirements |
| [review_notes.md](review_notes.md) | Consistency/completeness review, identified gaps, recommendations | You need to understand documentation limitations or areas needing improvement |

## Key Entry Points

| Task | Start At |
|------|----------|
| Understand the project | `codebase_info.md` → `architecture.md` |
| Modify the agent or tools | `components.md` (agent.py, tools.py sections) → `workflows.md` (Agent Tool-Calling Loop) |
| Add a new API endpoint | `interfaces.md` → `components.md` (chat.py, mock_erp.py sections) |
| Change data models | `data_models.md` → `components.md` (schemas.py section) |
| Debug a request flow | `workflows.md` (Chat Request Workflow) → `architecture.md` (Request Flow sequence) |
| Add a new policy document | `data_models.md` (Policy Document Corpus) → `workflows.md` (Document Ingestion Workflow) |
| Understand role access | `data_models.md` (ChromaDB schema + corpus table) → `components.md` (retriever.py section) |
| Update dependencies | `dependencies.md` |

## Architecture Summary

The system is a **RAG-based copilot** with:
- **FastAPI** backend serving a chat API and static frontend
- **LangGraph ReAct agent** (gpt-4o-mini) that autonomously calls tools
- **4 tools**: policy_search (ChromaDB), erp_po_lookup, erp_vendor_lookup, approver_chain_lookup
- **Role-based access control** via boolean metadata fields in ChromaDB
- **Prompt injection defense**: malicious docs excluded at ingestion + anti-injection system prompt
- **Structured JSON logging** to stdout and `logs/copilot.log`
- **Vanilla JS frontend** with chat bubbles, citations, collapsible tool usage

## File Relationships

```mermaid
graph TD
    INDEX[index.md<br/>This file — start here]
    INFO[codebase_info.md<br/>Tech stack & config]
    ARCH[architecture.md<br/>System diagrams & patterns]
    COMP[components.md<br/>Module details]
    INTF[interfaces.md<br/>API & tool contracts]
    DATA[data_models.md<br/>Schemas & data]
    WORK[workflows.md<br/>Process flows]
    DEPS[dependencies.md<br/>Packages & services]
    REV[review_notes.md<br/>Gaps & recommendations]

    INDEX --> INFO
    INDEX --> ARCH
    INDEX --> COMP
    INDEX --> INTF
    INDEX --> DATA
    INDEX --> WORK
    INDEX --> DEPS
    INDEX --> REV

    ARCH -.->|"design patterns"| COMP
    COMP -.->|"API specs"| INTF
    INTF -.->|"data contracts"| DATA
    WORK -.->|"module locations"| COMP
    DEPS -.->|"used by"| COMP
```
