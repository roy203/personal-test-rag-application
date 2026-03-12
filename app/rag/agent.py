import logging
import time

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from app.config import get_settings
from app.rag.retriever import RoleFilteredRetriever
from app.rag.prompts import SYSTEM_PROMPT, format_context

logger = logging.getLogger(__name__)


class CopilotChain:
    """Basic RAG chain: retrieve → format context → call LLM → parse response."""

    def __init__(self):
        settings = get_settings()
        self._retriever = RoleFilteredRetriever(
            chroma_persist_dir=settings.chroma_persist_dir,
            embedding_model=settings.embedding_model,
            api_key=settings.openai_api_key,
        )
        self._llm = ChatOpenAI(
            model=settings.openai_model,
            api_key=settings.openai_api_key,
            temperature=0,
        )

    def run(self, query: str, role: str) -> dict:
        """Execute the RAG chain and return a ChatResponse-compatible dict."""
        start = time.time()

        chunks = self._retriever.retrieve(query, role=role, top_k=5)
        context = format_context(chunks)
        system_msg = SYSTEM_PROMPT.format(context=context)

        response = self._llm.invoke([
            SystemMessage(content=system_msg),
            HumanMessage(content=query),
        ])

        answer = response.content
        citations = self._extract_citations(chunks, answer)
        latency_ms = int((time.time() - start) * 1000)

        return {
            "answer": answer,
            "citations": citations,
            "tools_used": [],
            "latency_ms": latency_ms,
        }

    def _extract_citations(self, chunks: list[dict], answer: str) -> list[dict]:
        """Build citation objects from retrieved chunks that appear in the answer."""
        citations = []
        seen = set()
        for chunk in chunks:
            doc_id = chunk["doc_id"]
            if doc_id in seen:
                continue
            if doc_id in answer:
                excerpt = chunk["content"][:200].strip()
                citations.append({
                    "doc_id": doc_id,
                    "title": chunk["title"],
                    "section": chunk["section"],
                    "excerpt": excerpt,
                })
                seen.add(doc_id)
        return citations
