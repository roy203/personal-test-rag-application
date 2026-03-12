# Task: LangChain Tool Definitions

## Description
Define four LangChain tools that the agent will use: three for ERP/org data lookups (PO, vendor, approver chain) and one for policy document search. These tools wrap the mock ERP functions and the role-filtered retriever.

## Background
The LangChain agent needs structured tool definitions to decide which tools to call based on user queries. Each tool has a name, description, input schema, and a callable function. The ERP tools call the mock data functions directly (not via HTTP) for efficiency. The policy_search tool wraps the role-filtered retriever from Step 3.

## Reference Documentation
**Required:**
- Design: .agents/planning/rag-copilot/pdd/design/detailed-design.md

**Note:** You MUST read the detailed design document before beginning implementation. Refer to Section 4.2.7 (Tool Definitions) for the tool specification table.

## Technical Requirements
1. Create `app/rag/tools.py` with four LangChain `StructuredTool` or `Tool` definitions:
   - `erp_po_lookup(po_number: str)` — looks up PO data by calling mock ERP data functions directly
   - `erp_vendor_lookup(vendor_id: str)` — looks up vendor data by calling mock data directly
   - `approver_chain_lookup(requestor: str)` — looks up approver chain by calling mock data directly
   - `policy_search(query: str)` — searches policy documents using the role-filtered retriever
2. Each tool must have a clear, descriptive `description` that helps the LLM decide when to use it
3. ERP tools should call the mock data lookup functions directly from `app/api/mock_erp.py` (import the data dicts or lookup functions, NOT make HTTP calls)
4. `policy_search` must accept the user's role as context (via closure or partial) to enable role filtering
5. Create a factory function `get_tools(role: str, retriever)` that returns the list of tools configured for a specific role

## Dependencies
- `app/api/mock_erp.py` from Task 1 (mock data and lookup functions)
- `app/rag/retriever.py` from Step 3 (role-filtered retriever)
- Packages: `langchain`

## Implementation Approach
1. Refactor mock_erp.py to expose data lookup functions separate from the FastAPI endpoints
2. Create tool wrapper functions for each ERP lookup
3. Create the policy_search tool wrapping the retriever with role context
4. Implement `get_tools()` factory that binds role to the policy_search tool
5. Write tests verifying each tool is callable and returns expected data

## Acceptance Criteria

1. **ERP PO Tool Returns Data**
   - Given the erp_po_lookup tool
   - When called with po_number="PO-10481"
   - Then it returns PO data as a formatted string or dict

2. **ERP Vendor Tool Returns Data**
   - Given the erp_vendor_lookup tool
   - When called with vendor_id="V-201"
   - Then it returns vendor data including name and risk tier

3. **Approver Chain Tool Returns Data**
   - Given the approver_chain_lookup tool
   - When called with requestor="Jane Kim"
   - Then it returns the approval chain (manager, director, vp)

4. **Policy Search Tool Respects Role**
   - Given the policy_search tool configured for role="Employee"
   - When searching for supplier cybersecurity
   - Then DOC-002 chunks are NOT returned

5. **Tool Descriptions Are Informative**
   - Given each tool definition
   - When examining the description
   - Then it clearly explains what the tool does and when to use it

6. **Unit Tests Pass**
   - Given the test suite for tools
   - When running `pipenv run pytest tests/test_tools.py`
   - Then all tests pass including data retrieval and role filtering

## Metadata
- **Complexity**: Medium
- **Labels**: LangChain, Tools, Agent, RAG
- **Required Skills**: LangChain StructuredTool, function wrapping, closures
