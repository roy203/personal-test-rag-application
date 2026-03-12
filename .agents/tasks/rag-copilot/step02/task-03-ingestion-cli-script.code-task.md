# Task: Ingestion CLI Script

## Description
Create the CLI entry point script that runs the document ingestion pipeline and wire it together with the ingestion module. Verify end-to-end that documents are ingested into ChromaDB correctly.

## Background
The ingestion pipeline needs a CLI entry point so users can run `pipenv run python scripts/ingest.py` to populate the vector store. This script loads configuration, invokes the ingestion pipeline, and reports results.

## Reference Documentation
**Required:**
- Design: .agents/planning/rag-copilot/pdd/design/detailed-design.md

**Note:** You MUST read the detailed design document before beginning implementation. Refer to Section 4.1 (Project Structure) for script location.

## Technical Requirements
1. Create `scripts/ingest.py` that:
   - Loads configuration from `app/config.py`
   - Calls `ingest_documents()` from `app/rag/ingestion.py` with correct paths
   - Prints summary: number of documents processed, excluded, and total chunks stored
   - Handles errors gracefully (missing docs dir, missing API key, etc.)
2. Add a `--docs-dir` CLI argument (default: `docs/`)
3. Add a `--chroma-dir` CLI argument (default: from config)
4. Ensure the script works when run from the project root directory

## Dependencies
- `app/rag/ingestion.py` from Task 2
- `app/config.py` from Step 1
- Policy documents from Task 1

## Implementation Approach
1. Create `scripts/ingest.py` with `argparse` for CLI arguments
2. Import and call the ingestion pipeline
3. Add error handling and summary output
4. Test by running the script and verifying ChromaDB contents

## Acceptance Criteria

1. **Script Runs Successfully**
   - Given policy documents exist in `docs/` and API key is configured
   - When running `pipenv run python scripts/ingest.py`
   - Then the script completes without errors and prints a summary

2. **Summary Shows Correct Counts**
   - Given 6 documents (5 valid + 1 excluded)
   - When ingestion completes
   - Then output shows 5 documents ingested, 1 excluded, and total chunk count

3. **ChromaDB Is Populated**
   - Given the script has run
   - When checking the ChromaDB collection
   - Then the `policy_docs` collection exists with chunks from all 5 valid documents

4. **Error Handling Works**
   - Given a missing `docs/` directory
   - When running the script
   - Then a clear error message is displayed instead of a traceback

## Metadata
- **Complexity**: Low
- **Labels**: CLI, Scripts, Ingestion, DevOps
- **Required Skills**: argparse, Python scripting
