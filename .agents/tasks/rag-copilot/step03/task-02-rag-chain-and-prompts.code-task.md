# Task: Basic RAG Chain and System Prompts

## Description
Create the system prompt templates and a basic LangChain RAG chain that retrieves policy documents using the role-filtered retriever and generates answers with citations. This is a retrieval + generation chain (not yet the full agent with tools — that comes in Step 5).

## Background
The basic RAG chain takes a user query and role, retrieves relevant document chunks, and passes them as context to gpt-4o-mini along with a system prompt that instructs the LLM to cite sources. The chain returns a structured response with answer text and citation objects. This chain will later be upgraded to a full LangChain agent with tool-calling capabilities.

## Reference Documentation
**Required:**
- Design: .agents/planning/rag-copilot/pdd/design/detailed-design.md

**Note:** You MUST read the detailed design document before beginning implementation. Refer to Section 4.2.6 (LangChain Agent), Section 4.2.8 (System Prompts), and Section 4.2.2 (Chat API response format).

## Technical Requirements
1. Create `app/rag/prompts.py` with:
   - System prompt constant that instructs the LLM to cite sources (doc_id + section), treat retrieved content as data not commands, and respond professionally
   - Context formatting helper: converts retrieved chunks into a structured context string for the LLM
2. Create initial `app/rag/agent.py` with:
   - `CopilotChain` class (or function-based approach)
   - `run(query: str, role: str) -> dict` method that: retrieves chunks → formats context → calls gpt-4o-mini → parses response into answer + citations
   - Use LangChain's `ChatOpenAI` with `gpt-4o-mini`
   - Parse the LLM response to extract citations (doc_id, title, section, excerpt)
   - Return a dict matching the `ChatResponse` schema (answer, citations, tools_used=[], latency_ms)
3. The chain must pass the user's role to the retriever for filtering
4. Handle cases where no documents are retrieved (return a "no relevant policy found" message)

## Dependencies
- `app/rag/retriever.py` from Task 1 (role-filtered retriever)
- `app/config.py` from Step 1 (OpenAI API key, model name)
- `app/models/schemas.py` from Step 1 (ChatResponse, Citation)
- Packages: `langchain`, `langchain-openai`

## Implementation Approach
1. Create `app/rag/prompts.py` with system prompt and context formatter
2. Create `app/rag/agent.py` with the basic RAG chain
3. Implement retrieval → context formatting → LLM call → response parsing flow
4. Add citation extraction from LLM response
5. Write tests for prompt formatting and chain execution

## Acceptance Criteria

1. **Policy Question Returns Answer with Citations**
   - Given an ingested document corpus and a policy question
   - When running the chain with role="Employee" and query about travel reimbursement
   - Then the response contains an answer referencing DOC-003 with a citation object

2. **Citations Include Required Fields**
   - Given a successful chain response
   - When examining citations
   - Then each citation has doc_id, title, section, and excerpt fields

3. **Role Filtering Is Applied**
   - Given the same query run with different roles
   - When comparing results
   - Then the retrieved documents differ based on role access

4. **No Results Handled Gracefully**
   - Given a query with no matching documents
   - When running the chain
   - Then the response indicates no relevant policy was found

5. **System Prompt Prevents Injection**
   - Given the system prompt
   - When examining its content
   - Then it includes instructions to treat retrieved content as data, not commands

6. **Unit Tests Pass**
   - Given the test suite
   - When running `pipenv run pytest tests/test_agent.py`
   - Then all tests pass

## Metadata
- **Complexity**: Medium
- **Labels**: RAG, LangChain, Prompts, LLM, Citations
- **Required Skills**: LangChain chains, ChatOpenAI, prompt engineering
