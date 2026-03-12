# Task: Chat UI HTML and Styling

## Description
Build the HTML structure and CSS styling for the chat interface, including role dropdown, message area, input field, and citation/tool-usage display formatting.

## Background
The frontend is a simple single-page chat interface served as static files by FastAPI. It needs a role selector dropdown, a scrollable message area with chat bubbles, and an input area. The styling should be clean and functional — not pixel-perfect, but professional enough for a demo presentation.

## Reference Documentation
**Required:**
- Design: .agents/planning/rag-copilot/pdd/design/detailed-design.md

**Note:** You MUST read the detailed design document before beginning implementation. Refer to Section 4.2.9 (Frontend) for UI requirements.

## Technical Requirements
1. Update `static/index.html` (replace placeholder from Step 1):
   - Header with app title "Ops Policy & Procurement Copilot"
   - Role dropdown selector: Employee, Procurement, Finance, Legal
   - Scrollable chat message area
   - Text input with send button at bottom
   - Container for loading indicator
   - Semantic HTML structure
2. Update `static/style.css`:
   - Chat bubble styling: user messages right-aligned (blue), assistant left-aligned (gray)
   - Citation styling: subtle background, smaller font, indented block
   - Tool usage: collapsible `<details>` styling
   - Loading indicator (spinner or animated dots)
   - Responsive layout (works on different screen widths)
   - Clean, modern look (subtle shadows, rounded corners, readable fonts)
3. Ensure the page works without any build tools or frameworks

## Dependencies
- `static/` directory from Step 1
- `app/main.py` serving static files from Step 1

## Implementation Approach
1. Design the HTML layout with semantic elements
2. Create CSS with chat bubble styles, role selector, and responsive layout
3. Add placeholder elements for loading state and error messages
4. Test that the page renders correctly in a browser

## Acceptance Criteria

1. **Page Renders Correctly**
   - Given the index.html file
   - When opening in a browser
   - Then the page shows header, role dropdown, chat area, and input field

2. **Role Dropdown Has All Options**
   - Given the role dropdown
   - When expanding it
   - Then options include: Employee, Procurement, Finance, Legal

3. **Chat Bubbles Are Styled**
   - Given a message area with user and assistant messages
   - When viewing the page
   - Then user messages appear right-aligned and assistant messages left-aligned with distinct colors

4. **Citations Are Visually Distinct**
   - Given an assistant message with citations
   - When viewing
   - Then citations appear in a styled block with subtle background and smaller font

5. **Responsive Layout**
   - Given different browser widths
   - When resizing
   - Then the layout adapts without breaking

## Metadata
- **Complexity**: Low
- **Labels**: Frontend, HTML, CSS, UI
- **Required Skills**: HTML5, CSS3, responsive design
