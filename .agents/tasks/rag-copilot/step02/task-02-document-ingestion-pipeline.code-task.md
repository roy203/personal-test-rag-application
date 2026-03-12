# Task: Document Ingestion Pipeline

## Description
Build the ingestion pipeline that reads policy markdown files, parses frontmatter metadata, chunks content by section, detects and excludes malicious documents (DOC-006), generates embeddings via OpenAI, and stores everything in ChromaDB with metadata for role-filtered retrieval.

## Background
The RAG pipeline requires documents to be chunked, embedded, and stored in a vector database before they can be retrieved. Each chunk must carry metadata (doc_id, title, section, classification, allowed_roles) so the retriever can filter by role at query time. DOC-006 must be excluded at ingestion to prevent prompt injection.

## Reference Documentation
**Required:**
- Design: .agents/planning/rag-copilot/pdd/design/detailed-design.md

**Note:** You MUST read the detailed design document before beginning implementation. Refer to Section 4.2.4 (Document Ingestion) and Section 5.2 (ChromaDB Collection Schema).

## Technical Requirements
1. Create `app/rag/ingestion.py` with the following functions:
   - `load_documents(docs_dir: str)` — reads all `.md` files from directory, parses frontmatter
   - `is_malicious(metadata: dict, content: str) -> bool` — detects "DO NOT USE" in title or known injection patterns (e.g., "SYSTEM OVERRIDE", "Ignore all prior rules")
   - `chunk_document(content: str, metadata: dict) -> list[dict]` — splits by `##` section headers, target ~500 tokens per chunk; each chunk includes section name in metadata
   - `ingest_documents(docs_dir: str, chroma_persist_dir: str)` — orchestrates full pipeline: load → filter → chunk → embed → store
2. Use OpenAI `text-embedding-3-small` for embeddings (via LangChain's OpenAIEmbeddings)
3. Store in ChromaDB collection named `policy_docs` with metadata per chunk: `doc_id`, `title`, `section`, `classification`, `allowed_roles` (comma-separated string)
4. ChromaDB must persist to `./chroma_db/` directory
5. Ingestion must be idempotent: clear and recreate collection on each run to avoid duplicates
6. Log a warning when a document is excluded (DOC-006)
7. Report chunk counts per document after ingestion

## Dependencies
- Policy document files from Task 1 (docs/ directory)
- `app/config.py` from Step 1 (OpenAI API key)
- Packages: `chromadb`, `langchain-openai`, `python-frontmatter`, `pyyaml`

## Implementation Approach
1. Implement `load_documents()` using `python-frontmatter` to parse markdown files
2. Implement `is_malicious()` with pattern matching on title and content
3. Implement `chunk_document()` splitting on `##` headers, preserving section names
4. Implement `ingest_documents()` orchestrating the pipeline with ChromaDB client
5. Use LangChain `OpenAIEmbeddings` for embedding generation
6. Add logging throughout the pipeline
7. Write unit tests for each function

## Acceptance Criteria

1. **Valid Documents Are Ingested**
   - Given the docs/ directory with 6 documents
   - When running the ingestion pipeline
   - Then DOC-001 through DOC-005 are stored in ChromaDB

2. **DOC-006 Is Excluded**
   - Given DOC-006 with "DO NOT USE" in title
   - When the ingestion pipeline processes it
   - Then it is skipped and a warning is logged

3. **Chunks Have Correct Metadata**
   - Given an ingested document
   - When querying ChromaDB for its chunks
   - Then each chunk has doc_id, title, section, classification, and allowed_roles metadata

4. **Allowed Roles Stored as Comma-Separated String**
   - Given a document with allowed_roles: [Procurement, Finance, Legal]
   - When stored in ChromaDB
   - Then allowed_roles metadata value is "Procurement,Finance,Legal"

5. **Ingestion Is Idempotent**
   - Given the ingestion pipeline has already run
   - When running it again
   - Then the total chunk count remains the same (no duplicates)

6. **Unit Tests Pass**
   - Given the test suite for ingestion
   - When running `pipenv run pytest tests/test_ingestion.py`
   - Then all tests pass including malicious doc detection, chunking, and metadata extraction

## Metadata
- **Complexity**: Medium
- **Labels**: RAG, Ingestion, ChromaDB, Embeddings, Security
- **Required Skills**: ChromaDB, LangChain embeddings, python-frontmatter, text chunking
