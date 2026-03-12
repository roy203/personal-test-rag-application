import json
import logging
import re
import time

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langgraph.prebuilt import create_react_agent

from app.config import get_settings
from app.rag.retriever import RoleFilteredRetriever
from app.rag.prompts import SYSTEM_PROMPT
from app.rag.tools import get_tools

logger = logging.getLogger(__name__)


class CopilotAgent:
    """LangChain agent with tool-calling for policy Q&A and ERP lookups."""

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
        """Execute the agent and return a ChatResponse-compatible dict."""
        start = time.time()

        tools = get_tools(role=role, retriever=self._retriever)
        agent = create_react_agent(self._llm, tools, prompt=SYSTEM_PROMPT)

        result = agent.invoke({"messages": [HumanMessage(content=query)]})

        messages = result.get("messages", [])
        answer = ""
        for msg in reversed(messages):
            if isinstance(msg, AIMessage) and msg.content and not msg.tool_calls:
                answer = msg.content
                break

        tools_used = self._extract_tools_used(messages)
        citations = self._extract_citations(answer, messages)
        latency_ms = int((time.time() - start) * 1000)

        return {
            "answer": answer,
            "citations": citations,
            "tools_used": tools_used,
            "latency_ms": latency_ms,
        }

    def _extract_tools_used(self, messages: list) -> list[dict]:
        """Extract tool usage info from agent messages."""
        tools_used = []
        tool_calls_map = {}

        for msg in messages:
            if isinstance(msg, AIMessage) and msg.tool_calls:
                for tc in msg.tool_calls:
                    tool_calls_map[tc["id"]] = {
                        "tool": tc["name"],
                        "params": tc.get("args", {}),
                    }
            elif isinstance(msg, ToolMessage):
                tc_id = msg.tool_call_id
                if tc_id in tool_calls_map:
                    entry = tool_calls_map[tc_id]
                    fields_used = []
                    try:
                        obs_data = json.loads(msg.content)
                        if isinstance(obs_data, dict) and "error" not in obs_data:
                            fields_used = list(obs_data.keys())
                    except (json.JSONDecodeError, TypeError):
                        pass
                    entry["fields_used"] = fields_used
                    tools_used.append(entry)

        return tools_used

    def _extract_citations(self, answer: str, messages: list) -> list[dict]:
        """Extract policy citations from the answer and tool results."""
        citations = []
        seen = set()

        doc_pattern = re.compile(r"DOC-\d+")
        mentioned_docs = set(doc_pattern.findall(answer))

        for msg in messages:
            if isinstance(msg, ToolMessage):
                content = msg.content or ""
                for line in content.split("\n\n"):
                    doc_match = re.match(r"\[(DOC-\d+),\s*(.+?)\]:", line)
                    if doc_match:
                        doc_id = doc_match.group(1)
                        section = doc_match.group(2).strip()
                        if doc_id in mentioned_docs and doc_id not in seen:
                            excerpt = line[doc_match.end():].strip()[:200]
                            citations.append({
                                "doc_id": doc_id,
                                "title": section,
                                "section": section,
                                "excerpt": excerpt,
                            })
                            seen.add(doc_id)

        if not citations:
            for doc_id in mentioned_docs:
                if doc_id not in seen:
                    citations.append({
                        "doc_id": doc_id,
                        "title": doc_id,
                        "section": "Referenced in answer",
                        "excerpt": "",
                    })
                    seen.add(doc_id)

        return citations


# Alias for backward compatibility
CopilotChain = CopilotAgent
