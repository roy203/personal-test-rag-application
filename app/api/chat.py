import logging
import time

from fastapi import APIRouter, HTTPException

from app.models.schemas import ChatRequest, ChatResponse, Citation, ToolUsage
from app.rag.agent import CopilotChain

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["chat"])

_chain: CopilotChain | None = None


def _get_chain() -> CopilotChain:
    global _chain
    if _chain is None:
        _chain = CopilotChain()
    return _chain


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Process a chat query through the RAG pipeline."""
    try:
        chain = _get_chain()
        result = chain.run(query=request.query, role=request.role)

        citations = [
            Citation(**c) for c in result["citations"]
        ]
        tools_used = [
            ToolUsage(**t) for t in result["tools_used"]
        ]

        return ChatResponse(
            answer=result["answer"],
            citations=citations,
            tools_used=tools_used,
            latency_ms=result["latency_ms"],
        )
    except Exception as e:
        logger.error("Chat endpoint error: %s", str(e))
        raise HTTPException(status_code=500, detail=str(e))
