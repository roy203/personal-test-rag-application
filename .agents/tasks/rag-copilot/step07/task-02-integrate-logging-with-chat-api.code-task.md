# Task: Integrate Logging with Chat API

## Description
Wire the structured logger into the chat API endpoint so every request/response cycle is automatically logged with query, role, retrieved doc_ids, tool calls, and latency.

## Background
The logger module from Task 1 provides the logging infrastructure. Now it needs to be integrated into the actual chat API flow. The chat endpoint must capture metadata from the agent execution (which docs were retrieved, which tools were called) and pass it to the logger along with timing data.

## Reference Documentation
**Required:**
- Design: .agents/planning/rag-copilot/pdd/design/detailed-design.md

**Note:** You MUST read the detailed design document before beginning implementation. Refer to Section 4.2.10 (Logger) and Section 4.2.2 (Chat API).

## Technical Requirements
1. Update `app/api/chat.py` to:
   - Call `setup_logging()` (or ensure it's called during app startup in `main.py`)
   - Capture start time before agent invocation
   - Extract retrieved doc_ids from the agent execution results
   - Extract tool names and parameters from the agent execution trace
   - Calculate latency (end time - start time)
   - Call `log_request()` with all collected data after each request
   - Log errors with status="error" when exceptions occur
2. Update `app/main.py` to call `setup_logging()` on startup
3. Ensure the agent returns sufficient metadata for logging (doc_ids, tool calls)
4. Update `app/rag/agent.py` if needed to expose execution metadata

## Dependencies
- `app/logging/logger.py` from Task 1
- `app/api/chat.py` from Step 5
- `app/rag/agent.py` from Step 5

## Implementation Approach
1. Add `setup_logging()` call to app startup in `main.py`
2. Update agent to return execution metadata (doc_ids retrieved, tools called)
3. Update chat.py to collect and log all required fields
4. Test end-to-end logging by making chat requests and checking log output

## Acceptance Criteria

1. **Every Chat Request Is Logged**
   - Given multiple chat requests
   - When checking `logs/copilot.log`
   - Then each request has a corresponding log entry

2. **Doc IDs Are Captured**
   - Given a policy question that retrieves DOC-003
   - When the request is logged
   - Then retrieved_doc_ids includes "DOC-003"

3. **Tool Calls Are Captured**
   - Given a PO question that triggers erp_po_lookup
   - When the request is logged
   - Then tools_called includes "erp_po_lookup"

4. **Latency Is Accurate**
   - Given a chat request
   - When examining the log entry
   - Then latency_ms is a positive integer reflecting actual processing time

5. **Errors Are Logged**
   - Given a request that causes an error
   - When the error occurs
   - Then a log entry is written with status="error"

6. **Unit Tests Pass**
   - Given the test suite
   - When running `pipenv run pytest tests/test_chat_api.py`
   - Then all logging-related tests pass

## Metadata
- **Complexity**: Low
- **Labels**: Logging, Integration, Chat API
- **Required Skills**: Python logging, FastAPI middleware
