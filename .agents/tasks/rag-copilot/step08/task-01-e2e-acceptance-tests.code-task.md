# Task: End-to-End Acceptance Tests

## Description
Create comprehensive end-to-end tests that verify all four acceptance criteria: policy Q&A with citations, tool-augmented PO queries, role-based filtering, and request logging.

## Background
The four acceptance criteria define what "done" means for the entire project. These tests exercise the full stack: frontend → API → agent → retriever/tools → ChromaDB/mock ERP → response with citations. They serve as the final validation that the system works as specified.

## Reference Documentation
**Required:**
- Design: .agents/planning/rag-copilot/pdd/design/detailed-design.md

**Note:** You MUST read the detailed design document before beginning implementation. Refer to Section 7 (Testing Strategy) for test scenarios and Section 2 (Detailed Requirements) for acceptance criteria.

## Technical Requirements
1. Create `tests/test_e2e.py` with end-to-end tests:
   - **Test 1: Policy Q&A with citations** — Ask a travel reimbursement question as Employee, verify answer cites DOC-003 with section and excerpt
   - **Test 2: Tool-augmented PO query** — Ask about PO-10481 approval as Procurement, verify answer uses erp_po_lookup tool and cites DOC-001 approval thresholds
   - **Test 3: Role filtering** — Ask about supplier cybersecurity as Employee, verify DOC-002 is NOT in the response; repeat as Legal, verify DOC-002 IS in the response
   - **Test 4: Logging** — Make a chat request, verify `logs/copilot.log` contains an entry with query, doc_ids, tools, and latency
2. Tests should use FastAPI TestClient against the full application
3. Tests require ChromaDB to be populated (run ingestion as a fixture)
4. Tests will make real OpenAI API calls (mark as integration tests that can be skipped without API key)

## Dependencies
- All previous steps (1-7) must be complete
- ChromaDB populated with documents (Step 2)
- OpenAI API key configured in `.env`

## Implementation Approach
1. Create test fixtures for app initialization and ChromaDB population
2. Write each acceptance test following the specified scenarios
3. Add pytest marks for integration tests (can be skipped)
4. Run full test suite and verify all pass

## Acceptance Criteria

1. **Policy Q&A Test Passes**
   - Given an ingested corpus and running app
   - When asking about travel reimbursement as Employee
   - Then test verifies answer contains DOC-003 citation with relevant excerpt

2. **Tool-Augmented Query Test Passes**
   - Given mock ERP data and ingested policies
   - When asking about PO-10481 approval as Procurement
   - Then test verifies tools_used includes erp_po_lookup and citations reference DOC-001

3. **Role Filtering Test Passes**
   - Given the same query with Employee vs Legal roles
   - When comparing results
   - Then Employee cannot access DOC-002 but Legal can

4. **Logging Test Passes**
   - Given a completed chat request
   - When reading the log file
   - Then an entry exists with all required fields

## Metadata
- **Complexity**: Medium
- **Labels**: Testing, E2E, Acceptance, Integration
- **Required Skills**: pytest, FastAPI TestClient, test fixtures
