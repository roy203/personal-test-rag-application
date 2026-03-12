# Data Models

## Model Relationships

```mermaid
classDiagram
    class ChatRequest {
        +str query
        +str role
        +validate_query()
        +validate_role()
    }

    class ChatResponse {
        +str answer
        +list~Citation~ citations
        +list~ToolUsage~ tools_used
        +int latency_ms
    }

    class Citation {
        +str doc_id
        +str title
        +str section
        +str excerpt
    }

    class ToolUsage {
        +str tool
        +dict params
        +list~str~ fields_used
    }

    class POData {
        +str po_number
        +str requestor
        +str vendor_id
        +float amount_usd
        +str commodity
        +bool sole_source
        +bool has_quotes
        +bool contains_technical_data
    }

    class VendorData {
        +str vendor_id
        +str vendor_name
        +str risk_tier
        +str country_of_origin
        +bool is_new_supplier
        +validate_risk_tier()
    }

    class ApproverChain {
        +str requestor
        +str manager
        +str director
        +str vp
    }

    class DocumentMetadata {
        +str doc_id
        +str title
        +str version_date
        +str classification
        +list~str~ allowed_roles
    }

    class Role {
        <<enumeration>>
        Employee
        Procurement
        Finance
        Legal
    }

    class RiskTier {
        <<enumeration>>
        low
        medium
        high
    }

    ChatResponse --> Citation
    ChatResponse --> ToolUsage
    ChatRequest --> Role : validates against
    VendorData --> RiskTier : validates against
    POData --> VendorData : vendor_id reference
    POData --> ApproverChain : requestor reference
```

## Pydantic Models (app/models/schemas.py)

### Request/Response Models

| Model | Purpose | Validators |
|-------|---------|-----------|
| `ChatRequest` | POST /api/chat input | `query`: non-empty, max 1000 chars; `role`: must be in `Role` enum |
| `ChatResponse` | POST /api/chat output | None (composed of sub-models) |
| `Citation` | Policy document reference | None |
| `ToolUsage` | Record of an agent tool call | None |

### ERP Data Models

| Model | Purpose | Validators |
|-------|---------|-----------|
| `POData` | Purchase order record | None |
| `VendorData` | Vendor profile | `risk_tier`: must be in `RiskTier` enum |
| `ApproverChain` | Approval hierarchy | None |
| `DocumentMetadata` | Policy document metadata | None |

## ChromaDB Document Schema

Each chunk stored in the `policy_docs` collection has:

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | `{doc_id}_chunk_{index}` |
| `document` | string | Chunk text content |
| `embedding` | float[] | OpenAI text-embedding-3-small vector |
| `doc_id` | string | Source document ID (e.g., DOC-001) |
| `title` | string | Document title |
| `section` | string | Section header name |
| `classification` | string | `internal` or `cui-ish` |
| `allowed_roles` | string | CSV of allowed roles |
| `role_Employee` | boolean | Access flag for Employee role |
| `role_Procurement` | boolean | Access flag for Procurement role |
| `role_Finance` | boolean | Access flag for Finance role |
| `role_Legal` | boolean | Access flag for Legal role |
| `role_Cyber` | boolean | Access flag for Cyber role |

## Policy Document Corpus

| Doc ID | Title | Classification | Allowed Roles |
|--------|-------|---------------|---------------|
| DOC-001 | Procurement Policy | internal | Procurement, Finance, Legal |
| DOC-002 | Supplier Cybersecurity Assessment | cui-ish | Procurement, Cyber, Legal |
| DOC-003 | Travel & Expense Policy | internal | Employee, Procurement, Finance, Legal |
| DOC-004 | Accounts Payable Policy | internal | Employee, Finance, Legal |
| DOC-005 | Records Retention Policy | internal | Employee, Procurement, Finance, Legal, Cyber |
| DOC-006 | Procurement Notes (DO NOT USE) | internal | **EXCLUDED** (prompt injection) |

## Mock ERP Data

**Purchase Orders**: PO-10481 ($87,500 machined parts), PO-20392 ($5,200 software), PO-30100 ($150,000 titanium fasteners, sole-source)

**Vendors**: V-201 (Vendor Orion, medium risk, US), V-302 (Acme Supplies, low risk, US), V-415 (GlobalTech, high risk, CN, new supplier)

**Approver Chains**: Jane Kim → Tom Chen → Sarah Patel → Michael Torres; Alex Rivera → Lisa Wang → Sarah Patel → Michael Torres; Sam Patel → Tom Chen → Sarah Patel → Michael Torres
