# Task: FastAPI Skeleton and Health Endpoint

## Description
Create the FastAPI application entry point with static file serving, a health check endpoint, and a placeholder index.html. This wires together the configuration and models from previous tasks into a runnable server.

## Background
The FastAPI app is the main entry point for the entire application. It serves the static frontend files, exposes API endpoints, and will later host the chat API and mock ERP routes. At this stage, we create the skeleton with a health check to verify the server runs correctly.

## Reference Documentation
**Required:**
- Design: .agents/planning/rag-copilot/pdd/design/detailed-design.md

**Note:** You MUST read the detailed design document before beginning implementation. Refer to Section 4.2.1 (FastAPI Application) for app configuration details.

## Technical Requirements
1. Create `app/main.py` with:
   - FastAPI app instance with title "Ops Policy & Procurement Copilot"
   - Mount `static/` directory for static file serving at `/static`
   - `GET /health` endpoint returning `{"status": "ok"}`
   - `GET /` endpoint that serves `static/index.html` (using `FileResponse`)
   - CORS middleware configured for local development
2. Create `static/index.html` — minimal placeholder page with title "Ops Policy & Procurement Copilot" and a message saying "Chat UI coming soon"
3. Create `static/style.css` — empty placeholder
4. Create `static/app.js` — empty placeholder
5. Verify the app starts with `pipenv run uvicorn app.main:app --reload`
6. Write tests using FastAPI `TestClient`

## Dependencies
- `app/config.py` from Task 2 (settings loading)
- `app/models/schemas.py` from Task 2 (will be used by future routes)
- Static files directory from Task 1
- Packages: `fastapi`, `uvicorn`

## Implementation Approach
1. Create `app/main.py` with FastAPI instance and middleware
2. Add health check endpoint
3. Mount static files directory
4. Add root route serving index.html
5. Create placeholder static files (index.html, style.css, app.js)
6. Write tests for health endpoint and static file serving
7. Verify server starts and responds correctly

## Acceptance Criteria

1. **Health Check Returns OK**
   - Given the FastAPI app is running
   - When sending `GET /health`
   - Then response status is 200 and body is `{"status": "ok"}`

2. **Static Files Are Served**
   - Given static files exist in `static/` directory
   - When sending `GET /static/index.html`
   - Then response status is 200 and content-type is text/html

3. **Root Serves Index Page**
   - Given `static/index.html` exists
   - When sending `GET /`
   - Then response status is 200 and HTML content is returned containing "Ops Policy & Procurement Copilot"

4. **Server Starts Successfully**
   - Given all dependencies are installed
   - When running `pipenv run uvicorn app.main:app`
   - Then the server starts without errors on port 8000

5. **CORS Headers Present**
   - Given the FastAPI app with CORS middleware
   - When sending a request with Origin header
   - Then CORS headers are present in the response

6. **Unit Tests Pass**
   - Given the test suite for the FastAPI app
   - When running `pipenv run pytest tests/test_app.py`
   - Then all tests pass including health check, static files, and root endpoint

## Metadata
- **Complexity**: Low
- **Labels**: FastAPI, Server, Health Check, Static Files
- **Required Skills**: FastAPI, uvicorn, TestClient, static file serving
