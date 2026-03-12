# Task: Structured Request Logger

## Description
Create the logging module that captures structured request/response data for every chat interaction, writing to both stdout and a log file.

## Background
The acceptance criteria require basic logging that captures query, retrieved doc_ids, tool calls made, and latency for each request. This supports auditability and debugging. The logger uses Python's built-in `logging` module with a custom formatter to produce structured log entries.

## Reference Documentation
**Required:**
- Design: .agents/planning/rag-copilot/pdd/design/detailed-design.md

**Note:** You MUST read the detailed design document before beginning implementation. Refer to Section 4.2.10 (Logger) for log format specification.

## Technical Requirements
1. Create `app/logging/logger.py` with:
   - `setup_logging()` function to configure the logging system on app startup
   - Python `logging` configured with dual handlers: stdout (StreamHandler) and file (FileHandler to `logs/copilot.log`)
   - `log_request(data: dict)` function that logs a structured record with fields: timestamp, query, role, retrieved_doc_ids, tools_called, latency_ms, status
   - Auto-create `logs/` directory if it doesn't exist
2. Log format should be human-readable but structured (e.g., key=value pairs or formatted JSON)
3. Log levels: INFO for successful requests, ERROR for failures
4. Ensure thread-safety for concurrent requests

## Dependencies
- `app/config.py` from Step 1 (log_file path)
- Python `logging` module (built-in)

## Implementation Approach
1. Create the logger module with setup and logging functions
2. Configure dual handlers (stdout + file)
3. Create structured log record format
4. Add auto-creation of logs/ directory
5. Write tests verifying log output and format

## Acceptance Criteria

1. **Log Entry Contains All Required Fields**
   - Given a successful chat request
   - When the request is logged
   - Then the log entry contains: timestamp, query, role, retrieved_doc_ids, tools_called, latency_ms, status="success"

2. **Logs Written to Both Stdout and File**
   - Given a logged request
   - When checking output
   - Then the entry appears in both stdout and `logs/copilot.log`

3. **Logs Directory Auto-Created**
   - Given the `logs/` directory does not exist
   - When `setup_logging()` is called
   - Then the directory is created automatically

4. **Error Scenarios Logged**
   - Given a failed chat request
   - When the error is logged
   - Then the log entry has status="error" with an error message

5. **Unit Tests Pass**
   - Given the test suite
   - When running `pipenv run pytest tests/test_logger.py`
   - Then all tests pass

## Metadata
- **Complexity**: Low
- **Labels**: Logging, Observability, Infrastructure
- **Required Skills**: Python logging module, file handling
