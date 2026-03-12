# Task: Chat JavaScript and API Integration

## Description
Build the JavaScript logic for the chat interface: send queries to the API, render responses with formatted citations and tool usage, handle loading states and errors.

## Background
The chat UI needs JavaScript to interact with the backend `POST /api/chat` endpoint. When the user types a question and hits send, the JS should capture the query and selected role, send the request, and render the response with properly formatted citations and collapsible tool usage details.

## Reference Documentation
**Required:**
- Design: .agents/planning/rag-copilot/pdd/design/detailed-design.md

**Note:** You MUST read the detailed design document before beginning implementation. Refer to Section 4.2.9 (Frontend) and Section 4.2.2 (Chat API response format).

## Technical Requirements
1. Update `static/app.js`:
   - Capture form submission (query text + selected role from dropdown)
   - Send `POST /api/chat` with JSON body `{query, role}` via `fetch()`
   - Render user message in chat area (right-aligned bubble)
   - Render assistant response with:
     - Answer text (left-aligned bubble)
     - Citations block: for each citation, show doc_id, title, section, and excerpt
     - Tool usage: collapsible `<details>` element listing tools called with parameters and fields used
   - Show loading indicator while waiting for response
   - Handle errors: display error message in chat if request fails
   - Auto-scroll to latest message
   - Support Enter key to send (Shift+Enter for newline)
2. No external JS frameworks — vanilla JavaScript only
3. Handle empty queries (prevent submission)

## Dependencies
- `static/index.html` and `static/style.css` from Task 1
- `POST /api/chat` endpoint from Step 5
- ChatResponse schema: `{answer, citations: [{doc_id, title, section, excerpt}], tools_used: [{tool, params, fields_used}], latency_ms}`

## Implementation Approach
1. Add event listeners for form submission and keyboard shortcuts
2. Implement `sendMessage()` function with fetch API
3. Implement `renderUserMessage()` and `renderAssistantMessage()` functions
4. Implement `renderCitations()` and `renderToolUsage()` helper functions
5. Add loading state management
6. Add error handling and display
7. Test with the running backend

## Acceptance Criteria

1. **Message Sends and Response Displays**
   - Given the chat UI with backend running
   - When typing a question and clicking send
   - Then the user message appears, a loading indicator shows, and the assistant response renders

2. **Citations Are Formatted**
   - Given a response with citations
   - When viewing the assistant message
   - Then each citation shows doc_id, title, section, and excerpt in a styled block

3. **Tool Usage Is Collapsible**
   - Given a response with tools_used
   - When viewing the assistant message
   - Then tool usage appears in a collapsible section showing tool name, parameters, and fields used

4. **Loading Indicator Shows**
   - Given a pending request
   - When waiting for the response
   - Then a loading indicator is visible and disappears when the response arrives

5. **Errors Are Handled**
   - Given a failed API request
   - When the request errors
   - Then an error message is displayed in the chat area

6. **Enter Key Sends Message**
   - Given the text input is focused
   - When pressing Enter
   - Then the message is sent (Shift+Enter inserts a newline)

## Metadata
- **Complexity**: Medium
- **Labels**: Frontend, JavaScript, API Integration, UX
- **Required Skills**: Vanilla JavaScript, Fetch API, DOM manipulation
