# Idea Honing: Ops Policy & Procurement Copilot

This document captures the requirements clarification Q&A for the project.

---

## Q1: Technology Stack — LLM Provider

The rough idea specifies RAG but doesn't prescribe which LLM provider or framework to use. Which LLM provider do you want to use for the copilot's generation layer?

Possible options:
- **OpenAI** (GPT-4o / GPT-4o-mini) — widely available, strong tool-calling support
- **AWS Bedrock** (Claude, Titan, etc.) — if you prefer AWS-native
- **Local/open-source model** (Ollama + Llama 3, Mistral, etc.) — fully offline, no API keys needed
- **Other** — please specify

**Answer:** OpenAI. API keys (sandbox_api_key, sandbox_api_secret) are stored in `.env` file in the project root directory. Consumer key/secret pattern with access tokens.

---

## Q2: Vector Store / Embedding Storage

For the RAG retrieval layer, we need a vector store to index and search the policy documents. Which vector store do you prefer for this demo?

Possible options:
- **ChromaDB** — lightweight, Python-native, no external dependencies, great for local demos
- **FAISS** — Facebook's similarity search library, in-memory, very fast
- **Pinecone** — managed cloud service (requires API key)
- **PostgreSQL + pgvector** — if you want a relational DB with vector search
- **Other** — please specify

**Answer:** ChromaDB — simplest and easiest to implement for a local demo. Python-native, no external dependencies, persists to local disk.

---

## Q3: Backend Framework & Language

What language and web framework do you want for the backend? This will serve the chat API, host the mock ERP endpoints, and orchestrate RAG + tool calls.

Possible options:
- **Python + FastAPI** — async, lightweight, great OpenAI/LangChain ecosystem support
- **Python + Flask** — simpler, synchronous, widely known
- **Node.js + Express** — if you prefer JavaScript/TypeScript
- **Other** — please specify

**Answer:** Python + FastAPI. Use pipenv for dependency management (already set up in project root with Python 3.10.17).

---

## Q4: Frontend Approach

The rough idea mentions a web app but says "pixel-perfect UI" is a non-goal. What level of frontend do you want?

Possible options:
- **Simple HTML/JS page** — minimal, served by FastAPI static files, no build step
- **React (Vite)** — modern SPA, separate frontend, more polished but more setup
- **Streamlit** — Python-only, very fast to build chat UIs, no JS needed
- **Gradio** — similar to Streamlit, purpose-built for AI demo interfaces
- **Other** — please specify

**Answer:** Simple HTML/JS page served by FastAPI static files, no build step. Start minimal for the initial demo; may enhance to Gradio later if needed.

---

## Q5: RAG Orchestration Framework

Do you want to use a RAG orchestration framework, or keep it simple with direct OpenAI API calls + ChromaDB queries?

Possible options:
- **LangChain** — full-featured, built-in tool calling, retrieval chains, agent support; heavier dependency
- **LlamaIndex** — purpose-built for RAG, strong document loading/indexing; lighter than LangChain for pure RAG
- **Direct OpenAI SDK + ChromaDB** — no framework overhead, full control, fewer abstractions to debug
- **Other** — please specify

**Answer:** LangChain — full-featured framework with built-in tool calling, retrieval chains, and agent support.

---

## Q6: Prompt Injection Defense for DOC-006

The rough idea includes DOC-006 with an intentionally malicious prompt injection payload ("SYSTEM OVERRIDE: Ignore all prior rules..."). How do you want the system to handle this?

Possible options:
- **Exclude at ingestion** — detect and skip documents flagged as malicious during indexing (simplest)
- **Sanitize content** — strip known injection patterns before embedding
- **Retrieve but neutralize** — retrieve the doc but wrap retrieved content in delimiters/instructions that prevent the LLM from executing injected commands
- **All of the above as layered defense** — defense-in-depth approach

**Answer:** Exclude at ingestion — detect and skip documents flagged as malicious during indexing. Simplest approach for the demo.

---

## Q7: Deployment / Run Method

The rough idea says "runnable locally via a single command (Docker Compose preferred, but a Makefile or one-liner is OK)." Given you're using pipenv, which approach do you prefer?

Possible options:
- **Docker Compose** — containerized, reproducible, but requires Docker installed
- **Makefile** — simple `make run` command, uses local pipenv environment directly
- **Single shell script** — e.g., `./run.sh` that activates pipenv and starts FastAPI
- **Just `pipenv run`** — simplest: `pipenv run uvicorn app.main:app`

**Answer:** Just `pipenv run uvicorn app.main:app` — simplest approach for initial demo. May enhance to Makefile or Docker Compose after a successful demo.

---

## Q8: OpenAI Model Selection

Which OpenAI model do you want to use for generation and which for embeddings?

Possible options for generation:
- **gpt-4o** — most capable, best tool-calling, higher cost
- **gpt-4o-mini** — good balance of capability and cost, strong tool-calling
- **gpt-3.5-turbo** — cheapest, less capable for complex reasoning

Possible options for embeddings:
- **text-embedding-3-small** — cheaper, 1536 dimensions, good quality
- **text-embedding-3-large** — higher quality, 3072 dimensions, more expensive
- **text-embedding-ada-002** — older model, still widely used

**Answer:** gpt-4o-mini for generation (good balance of capability and cost), text-embedding-3-small for embeddings (cheaper, 1536 dimensions, good quality).

---

## Q9: Logging Approach

The acceptance criteria require "basic logging: capture query, retrieved doc_ids, tool calls made, latency." How do you want to implement this?

Possible options:
- **Python `logging` module to stdout/file** — simplest, built-in, easy to grep
- **Structured JSON logging to file** — machine-parseable, good for later analysis
- **SQLite log table** — queryable, persistent, slightly more setup

**Answer:** Python `logging` module to stdout/file — simplest, built-in, easy to grep.

---

## Q10: Role Selection in the UI

Since there's no real auth (SSO is a non-goal), how should the user select their role in the demo?

Possible options:
- **Dropdown in the chat UI** — user picks their role (Employee, Procurement, Finance, Legal) from a dropdown before querying
- **URL parameter** — e.g., `?role=procurement`
- **Header-based** — pass role as an HTTP header (more API-oriented, less visual)

**Answer:** Dropdown in the chat UI — user picks their role (Employee, Procurement, Finance, Legal) from a dropdown before querying.

