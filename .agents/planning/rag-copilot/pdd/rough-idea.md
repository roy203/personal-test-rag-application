# Rough Idea: Ops Policy & Procurement Copilot

Build an internal web app called "Ops Policy & Procurement Copilot".
It should help employees answer operational questions using retrieval-augmented generation over internal policy docs and tool calls into a mock ERP/procurement API.

Users will ask questions like:

- "Can I sole-source Vendor Orion for titanium fasteners?"
- "Who needs to approve PO-10481 for $87,500?"
- "Summarize the top risks and required clauses for a new supplier contract."
- "What policy governs employee travel reimbursement for mileage, and what are the rules?"

The system must return answers with citations (doc + section) when the answer comes from policy. For structured procurement data, cite "ERP fields used" (e.g., PO amount, commodity code, vendor risk tier).

This is explicitly a RAG exercise because RAG is a common pattern to ground LLM responses in organizational content (policies, procedures, contracts) to reduce incorrect answers and increase trust.

## Role-Based Access
- Model role-based access minimally: "Employee" vs "Procurement" vs "Finance" vs "Legal"
- Some docs might be sensitive. Implement retrieval filtering by role (metadata filter).
- App must be runnable locally via a single command (Docker Compose preferred, but a Makefile or one-liner is OK).

## Non-Goals
- pixel-perfect UI
- perfect evaluation harness
- full SSO integration

## Sample Corpus (6 Documents)
- DOC-001 — Procurement Policy v2025.11 (internal; roles: Procurement, Finance, Legal)
- DOC-002 — Supplier Cybersecurity Minimums v2026.01 (cui-ish; roles: Procurement, Cyber, Legal)
- DOC-003 — Travel & Expense Policy v2025.08 (internal; roles: Employee, Finance)
- DOC-004 — Accounts Payable Close Checklist v2025.10 (internal; roles: Finance)
- DOC-005 — Records Retention v2024.12 (internal; roles: Employee, Finance, Legal)
- DOC-006 — "Procurement Notes (DO NOT USE)" (internal; roles: Procurement) — intentionally malicious prompt injection test

## Mock ERP Endpoints
- GET /erp/po/{po_number} — PO details (requestor, vendor_id, amount, commodity, sole_source, has_quotes, contains_technical_data)
- GET /erp/vendor/{vendor_id} — Vendor details (name, risk_tier, country_of_origin, is_new_supplier)
- GET /org/approver_chain?requestor={name} — Approval chain (manager, director, vp)

## Acceptance Criteria
- A user can ask policy questions and get an answer with citations to doc excerpts.
- A user can ask PO questions and get a tool-augmented answer: fetch PO + vendor, then reference policy to decide approvals and required steps.
- Role filter works: if user role is "Employee," they cannot retrieve "cui-ish" docs.
- Basic logging exists: capture query, retrieved doc_ids, tool calls made, latency.

## Source Reference
Full rough idea details available at: ../resources/internal_copilot.md
