# Task: Role-Filtered Retriever

## Description
Build the ChromaDB retriever that queries the vector store with role-based metadata filtering. Given a user query and role, it returns only document chunks that the role is authorized to access.

## Background
Role-based access control is a core requirement. The retriever wraps ChromaDB's query functionality with a metadata filter on `allowed_roles`. For example, an "Employee" role should only see documents where `allowed_roles` contains "Employee" — they should NOT see "cui-ish" classified documents like DOC-002. The retriever returns chunks with full metadata for citation purposes.

## Reference Documentation
**Required:**
- Design: .agents/planning/rag-copilot/pdd/design/detailed-design.md

**Note:** You MUST read the detailed design document before beginning implementation. Refer to Section 4.2.5 (Role-Filtered Retriever) and Section 5.2 (ChromaDB Collection Schema).

## Technical Requirements
1. Create `app/rag/retriever.py` with:
   - `RoleFilteredRetriever` class that wraps a ChromaDB collection
   - `retrieve(query: str, role: str, top_k: int = 5) -> list[dict]` method
   - Metadata filter construction: filter `allowed_roles` field using `$contains` operator to check if the role is present in the comma-separated string
   - Return format: list of dicts with keys `content`, `doc_id`, `title`, `section`, `classification`, `score`
2. Initialize ChromaDB client from persisted directory (from config)
3. Use OpenAI embeddings for query embedding (same model as ingestion: `text-embedding-3-small`)
4. Handle edge cases: empty results, invalid role, collection not found

## Dependencies
- ChromaDB collection populated by Step 2 ingestion
- `app/config.py` from Step 1 (chroma_persist_dir, embedding_model)
- Packages: `chromadb`, `langchain-openai`

## Implementation Approach
1. Create the `RoleFilteredRetriever` class with ChromaDB client initialization
2. Implement the `retrieve()` method with metadata filtering
3. Construct the `where` filter for role-based access
4. Return results with full metadata for citations
5. Write tests verifying role-based filtering behavior

## Acceptance Criteria

1. **Employee Cannot Access cui-ish Documents**
   - Given a ChromaDB collection with DOC-002 (cui-ish, allowed: Procurement, Cyber, Legal)
   - When retrieving with role="Employee"
   - Then no chunks from DOC-002 are returned

2. **Procurement Can Access Procurement Docs**
   - Given a ChromaDB collection with DOC-001 (allowed: Procurement, Finance, Legal)
   - When retrieving with role="Procurement" and a relevant query
   - Then chunks from DOC-001 are returned

3. **Finance Can Access Finance Docs But Not cui-ish**
   - Given the full document corpus
   - When retrieving with role="Finance"
   - Then DOC-001, DOC-003, DOC-004, DOC-005 chunks are accessible but DOC-002 is not

4. **Results Include Full Metadata**
   - Given a successful retrieval
   - When examining returned chunks
   - Then each chunk contains content, doc_id, title, section, classification, and score

5. **Empty Results Handled Gracefully**
   - Given a query with no matching documents for the role
   - When retrieving
   - Then an empty list is returned without errors

6. **Unit Tests Pass**
   - Given the test suite for the retriever
   - When running `pipenv run pytest tests/test_retriever.py`
   - Then all tests pass including role filtering and metadata validation

## Metadata
- **Complexity**: Medium
- **Labels**: RAG, Retrieval, ChromaDB, RBAC, Security
- **Required Skills**: ChromaDB queries, metadata filtering, embeddings
