# Task: Chat API Endpoint

## Description
Create the POST /api/chat FastAPI endpoint that accepts a user query and role, invokes the RAG chain, and returns a structured response with answer and citations. Wire together the chain with the FastAPI app.

## Background
The chat API is the main interface between the frontend and the RAG pipeline. It receives the user's question and selected role, passes them to the RAG chain, and returns a JSON response matching the ChatResponse schema. This endpoint will later be enhanced with tool usage logging and latency tracking.

## Reference Documentation
**Required:**
- Design: .agents/planning/rag-copilot/pdd/design/detailed-design.md

**Note:** You MUST read the detailed design document before beginning implementation. Refer to Section 4.2.2 (Chat API) for request/response contracts.

## Technical Requirements
1. Create `app/api/chat.py` with:
   - `POST /api/chat` endpoint accepting `ChatRequest` body (query: str, role: str)
   - Invoke the RAG chain from `app/rag/agent.py` with query and role
   - Return `ChatResponse` with answer, citations, tools_used (empty list for now), and latency_ms
   - Calculate latency (time from request start to response)
   - Handle errors: invalid role → 422, chain failure → 500 with error message
2. Create an APIRouter and register it in `app/main.py`
3. Validate the role field against allowed values (Employee, Procurement, Finance, Legal)

## Dependencies
- `app/rag/agent.py` from Task 2 (RAG chain)
- `app/models/schemas.py` from Step 1 (ChatRequest, ChatResponse)
- `app/main.py` from Step 1 (FastAPI app to register router)

## Implementation Approach
1. Create `app/api/chat.py` with the chat router and endpoint
2. Add request validation and error handling
3. Register the chat router in `app/main.py`
4. Write tests using FastAPI TestClient
5. Verify end-to-end: POST request → RAG chain → response with citations

## Acceptance Criteria

1. **Chat Endpoint Returns Response**
   - Given the RAG chain is configured and documents are ingested
   - When sending `POST /api/chat {"query": "What is the mileage reimbursement policy?", "role": "Employee"}`
   - Then response status is 200 and body contains answer with citations

2. **Invalid Role Returns 422**
   - Given a request with role "Admin" (not in allowed list)
   - When sending `POST /api/chat`
   - Then response status is 422 with validation error

3. **Response Matches ChatResponse Schema**
   - Given a successful response
   - When parsing the JSON body
   - Then it contains answer (str), citations (list), tools_used (list), latency_ms (int)

4. **Latency Is Tracked**
   - Given a successful request
   - When examining the response
   - Then latency_ms is a positive integer representing actual processing time

5. **Error Handling Works**
   - Given the RAG chain encounters an error
   - When processing the request
   - Then a 500 response is returned with an error message

6. **Unit Tests Pass**
   - Given the test suite for the chat API
   - When running `pipenv run pytest tests/test_chat_api.py`
   - Then all tests pass

## Metadata
- **Complexity**: Low
- **Labels**: API, FastAPI, Chat, Endpoint
- **Required Skills**: FastAPI routers, Pydantic validation, async Python
