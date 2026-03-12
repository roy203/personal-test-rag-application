# Task: Upgrade to Full LangChain Agent

## Description
Upgrade the basic RAG chain from Step 3 to a full LangChain agent with tool-calling capabilities. The agent autonomously decides which tools to call (policy search, ERP lookups) based on the user's query and combines results for complex multi-step reasoning.

## Background
The basic RAG chain only does retrieval + generation. For procurement questions like "Who needs to approve PO-10481?", the agent must: (1) fetch PO data via tool, (2) optionally fetch vendor data, (3) search policy for approval rules, (4) synthesize an answer citing both ERP fields and policy sections. This requires upgrading to a LangChain agent that can orchestrate multiple tool calls.

## Reference Documentation
**Required:**
- Design: .agents/planning/rag-copilot/pdd/design/detailed-design.md

**Note:** You MUST read the detailed design document before beginning implementation. Refer to Section 4.2.6 (LangChain Agent) and Section 4.2.8 (System Prompts).

## Technical Requirements
1. Upgrade `app/rag/agent.py`:
   - Replace the basic RAG chain with a LangChain agent using `create_openai_tools_agent` or `AgentExecutor`
   - Register all 4 tools from `app/rag/tools.py` using `get_tools(role, retriever)`
   - Use `gpt-4o-mini` as the LLM with tool-calling enabled
   - Configure with the system prompt from `app/rag/prompts.py`
2. Update `app/rag/prompts.py`:
   - Add tool-usage instructions to the system prompt
   - Instruct the agent to cite ERP fields used when answering from ERP data
   - Instruct the agent to look up PO → vendor → policy for approval questions
3. Update `app/api/chat.py`:
   - Pass the user's role to the agent (which passes it to `get_tools()`)
   - Extract tool usage information from the agent execution trace
   - Populate `tools_used` in `ChatResponse` with actual tool calls made
4. Structure the response to include both `citations` (from policy_search) and `tools_used` (from ERP calls)

## Dependencies
- `app/rag/tools.py` from Step 4 (tool definitions)
- `app/rag/retriever.py` from Step 3 (retriever)
- `app/rag/prompts.py` from Step 3 (system prompt — to be extended)
- `app/api/chat.py` from Step 3 (chat endpoint — to be updated)
- Packages: `langchain`, `langchain-openai`

## Implementation Approach
1. Refactor `app/rag/agent.py` to use LangChain agent executor
2. Extend system prompt with tool-usage instructions
3. Update chat.py to extract tool usage from agent trace
4. Test multi-step reasoning with procurement queries
5. Verify both policy-only and tool-augmented queries work

## Acceptance Criteria

1. **PO Approval Question Uses Multiple Tools**
   - Given the query "Who needs to approve PO-10481 for $87,500?" with role="Procurement"
   - When the agent processes it
   - Then it calls `erp_po_lookup` and `policy_search`, and the response cites both ERP fields and policy sections

2. **Pure Policy Question Uses Only Policy Search**
   - Given the query "What is the mileage reimbursement policy?" with role="Employee"
   - When the agent processes it
   - Then it calls only `policy_search` and returns citations from DOC-003

3. **Vendor Question Triggers Vendor Lookup**
   - Given the query "What is the risk tier for Vendor Orion?"
   - When the agent processes it
   - Then it calls `erp_vendor_lookup` and returns vendor data

4. **Response Includes tools_used**
   - Given a tool-augmented query
   - When examining the ChatResponse
   - Then `tools_used` contains entries with tool name, params, and fields_used

5. **Unknown PO Handled Gracefully**
   - Given the query "Who approves PO-99999?"
   - When the agent processes it
   - Then the response indicates the PO was not found

6. **Multi-Step Sole-Source Question**
   - Given "Can I sole-source Vendor Orion for titanium fasteners?" with role="Procurement"
   - When the agent processes it
   - Then it looks up the vendor, checks sole-source policy in DOC-001, and provides a grounded answer

7. **Unit Tests Pass**
   - Given the test suite
   - When running `pipenv run pytest tests/test_agent.py`
   - Then all tests pass

## Metadata
- **Complexity**: High
- **Labels**: LangChain, Agent, Tools, Multi-Step Reasoning, RAG
- **Required Skills**: LangChain agents, OpenAI tool calling, AgentExecutor, prompt engineering
