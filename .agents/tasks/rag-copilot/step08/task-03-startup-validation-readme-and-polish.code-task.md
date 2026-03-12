# Task: Startup Validation, README, and Demo Polish

## Description
Add startup validation checks, create a comprehensive README with setup and demo instructions, and polish edge cases for a clean demo experience.

## Background
For a successful demo presentation, the app needs to start cleanly with helpful error messages if prerequisites are missing, have clear documentation for setup, and handle edge cases gracefully. This is the final polish step before the demo.

## Reference Documentation
**Required:**
- Design: .agents/planning/rag-copilot/pdd/design/detailed-design.md

**Note:** You MUST read the detailed design document before beginning implementation. Refer to Section 3 (Architecture Overview) for the architecture diagram to include in README.

## Technical Requirements
1. Add startup validation in `app/main.py`:
   - Check that `.env` file exists and contains required API keys
   - Check that ChromaDB collection exists (prompt user to run ingestion if not)
   - Log clear error messages for missing prerequisites
   - Graceful degradation: start the server but show warnings
2. Create/update `README.md` in project root with:
   - Project title and description
   - Architecture overview (reference the mermaid diagram from design)
   - Prerequisites (Python 3.10+, pipenv, OpenAI API key)
   - Quick start instructions: `pipenv install`, configure `.env`, `pipenv run python scripts/ingest.py`, `pipenv run uvicorn app.main:app`
   - Example demo queries with expected behavior
   - Project structure overview
   - Role descriptions and access levels
3. Polish edge cases in chat API:
   - Empty query → return 422 with "Query cannot be empty"
   - Very long query (>1000 chars) → truncate or return 422
   - Timeout handling: 30-second timeout on agent execution
4. Polish frontend error display:
   - Show friendly error messages in the chat UI
   - Clear loading state on error

## Dependencies
- All previous steps (1-7) complete
- Full application functional

## Implementation Approach
1. Add startup event handler in `main.py` with validation checks
2. Write the README with all required sections
3. Add edge case handling in chat.py
4. Update frontend error handling if needed
5. Test startup with missing prerequisites
6. Do a full demo walkthrough to verify everything works

## Acceptance Criteria

1. **Startup Shows Warning for Missing ChromaDB**
   - Given ChromaDB collection does not exist
   - When starting the app
   - Then a warning is logged suggesting to run ingestion

2. **Startup Shows Error for Missing API Key**
   - Given `.env` is missing the API key
   - When starting the app
   - Then a clear error message is displayed

3. **README Is Complete**
   - Given the README.md file
   - When reading it
   - Then it contains: description, prerequisites, quick start, example queries, project structure

4. **Empty Query Returns 422**
   - Given an empty query string
   - When sending `POST /api/chat {"query": "", "role": "Employee"}`
   - Then response is 422 with descriptive error

5. **Full Demo Walkthrough Succeeds**
   - Given the app is started with `pipenv run uvicorn app.main:app`
   - When running through all example queries from the README
   - Then each query returns expected results with citations

## Metadata
- **Complexity**: Low
- **Labels**: Documentation, Polish, DevOps, UX, README
- **Required Skills**: Technical writing, FastAPI lifecycle events, error handling
