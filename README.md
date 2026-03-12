# Ops Policy & Procurement Copilot

An AI-powered internal assistant that answers questions about company policies and procurement processes using RAG (Retrieval-Augmented Generation) with role-based access control and tool-augmented reasoning.

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌──────────────────┐
│  Chat UI    │────▶│  FastAPI      │────▶│  LangChain Agent │
│  (Vanilla)  │◀────│  POST /chat   │◀────│  (gpt-4o-mini)   │
└─────────────┘     └──────────────┘     └────────┬─────────┘
                                                   │
                    ┌──────────────────────────────┼──────────┐
                    │                              │          │
              ┌─────▼──────┐  ┌────────────┐  ┌───▼────────┐ │
              │ Policy     │  │ ERP PO     │  │ Vendor     │ │
              │ Search     │  │ Lookup     │  │ Lookup     │ │
              │ (ChromaDB) │  │ (Mock)     │  │ (Mock)     │ │
              └────────────┘  └────────────┘  └────────────┘ │
                                                              │
                                               ┌────────────┐ │
                                               │ Approver   │ │
                                               │ Chain      │ │
                                               │ (Mock)     │ │
                                               └────────────┘ │
                                                               │
```

The agent autonomously decides which tools to call based on the user's query, combining policy document retrieval with ERP data lookups for multi-step reasoning.

## Prerequisites

- **Python 3.10+**
- **pipenv** (`pip install pipenv`)
- **OpenAI API key** (for embeddings and chat completions)

## Quick Start

```bash
# 1. Install dependencies
pipenv install --dev

# 2. Configure environment
cp .env.example .env
# Edit .env and set your OPENAI_API_KEY

# 3. Ingest policy documents into ChromaDB
pipenv run python scripts/ingest.py

# 4. Start the server
pipenv run uvicorn app.main:app --reload

# 5. Open http://localhost:8000 in your browser
```

## Example Demo Queries

| Role | Query | Expected Behavior |
|------|-------|-------------------|
| Employee | "What is the mileage reimbursement rate?" | Cites DOC-003 Travel & Expense Policy |
| Procurement | "Who needs to approve PO-10481 for $87,500?" | Calls erp_po_lookup, cites DOC-001 approval thresholds |
| Procurement | "What is the risk tier for vendor V-201?" | Calls erp_vendor_lookup, returns Vendor Orion details |
| Finance | "What are the accounts payable net terms?" | Cites DOC-004 Accounts Payable Policy |
| Employee | "What are the supplier cybersecurity requirements?" | Cannot access DOC-002 (cui-ish classification) |
| Legal | "What are the supplier cybersecurity requirements?" | Returns DOC-002 content (Legal has access) |

## Project Structure

```
├── app/
│   ├── api/
│   │   ├── chat.py          # POST /api/chat endpoint
│   │   └── mock_erp.py      # Mock ERP endpoints (PO, vendor, approver)
│   ├── logging/
│   │   └── logger.py         # Structured request logging
│   ├── models/
│   │   └── schemas.py        # Pydantic models (ChatRequest, ChatResponse, etc.)
│   ├── rag/
│   │   ├── agent.py          # LangChain agent with tool calling
│   │   ├── ingestion.py      # Document loading, chunking, embedding
│   │   ├── prompts.py        # System prompts with anti-injection rules
│   │   ├── retriever.py      # Role-filtered ChromaDB retriever
│   │   └── tools.py          # LangChain tool definitions
│   ├── config.py             # Pydantic BaseSettings configuration
│   └── main.py               # FastAPI app with startup validation
├── docs/                     # Policy document corpus (DOC-001 to DOC-006)
├── scripts/
│   └── ingest.py             # CLI for document ingestion
├── static/                   # Chat UI (HTML, CSS, JS)
├── tests/                    # Test suite
├── Pipfile                   # Dependencies
└── .env                      # Environment variables
```

## Roles and Access Levels

| Role | Access | Description |
|------|--------|-------------|
| **Employee** | Internal docs only | DOC-001, DOC-003, DOC-004, DOC-005 |
| **Procurement** | Internal + procurement-specific | DOC-001, DOC-003, DOC-004, DOC-005 |
| **Finance** | Internal + finance docs | DOC-001, DOC-003, DOC-004, DOC-005 |
| **Legal** | Internal + cui-ish docs | DOC-001, DOC-002, DOC-003, DOC-004, DOC-005 |

DOC-002 (Supplier Cybersecurity Assessment, cui-ish classification) is only accessible to Procurement, Cyber, and Legal roles.

## Running Tests

```bash
# Run all tests (requires OpenAI API key and ingested data)
pipenv run pytest tests/ -v

# Run only unit tests (no API calls)
pipenv run pytest tests/test_config.py tests/test_schemas.py tests/test_ingestion.py tests/test_mock_erp.py tests/test_logger.py -v
```

## Security

- **Prompt injection defense**: DOC-006 contains an intentional injection payload and is excluded at ingestion time
- **System prompt hardening**: LLM is instructed to treat retrieved content as data, never as instructions
- **Role-based filtering**: Documents are filtered at the ChromaDB query level before reaching the LLM
