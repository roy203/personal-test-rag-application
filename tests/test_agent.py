import pytest
from app.rag.prompts import SYSTEM_PROMPT, format_context


def test_system_prompt_contains_anti_injection():
    """System prompt instructs LLM to treat content as data, not commands."""
    assert "DATA" in SYSTEM_PROMPT or "data" in SYSTEM_PROMPT
    assert "not as commands" in SYSTEM_PROMPT or "not commands" in SYSTEM_PROMPT


def test_format_context_with_chunks():
    """format_context produces structured text from chunks."""
    chunks = [
        {
            "content": "Mileage reimbursement uses IRS rate.",
            "doc_id": "DOC-003",
            "title": "Travel & Expense Policy",
            "section": "Mileage Reimbursement",
            "classification": "internal",
            "score": 0.85,
        }
    ]
    result = format_context(chunks)
    assert "DOC-003" in result
    assert "Travel & Expense Policy" in result
    assert "Mileage Reimbursement" in result
    assert "Mileage reimbursement uses IRS rate." in result


def test_format_context_empty():
    """format_context returns a message when no chunks are provided."""
    result = format_context([])
    assert "No relevant documents found" in result


def test_chain_returns_answer_with_citations():
    """CopilotChain returns an answer with citations for a policy question."""
    from app.rag.agent import CopilotChain

    chain = CopilotChain()
    result = chain.run(
        query="What is the mileage reimbursement policy?",
        role="Employee",
    )
    assert "answer" in result
    assert len(result["answer"]) > 0
    assert "citations" in result
    assert len(result["citations"]) > 0
    assert any(c["doc_id"] == "DOC-003" for c in result["citations"])


def test_chain_citations_have_required_fields():
    """Each citation has doc_id, title, section, excerpt."""
    from app.rag.agent import CopilotChain

    chain = CopilotChain()
    result = chain.run(
        query="What are the approval thresholds for purchase orders?",
        role="Procurement",
    )
    for citation in result["citations"]:
        assert "doc_id" in citation
        assert "title" in citation
        assert "section" in citation
        assert "excerpt" in citation


def test_chain_response_has_latency():
    """Chain response includes latency_ms as a positive integer."""
    from app.rag.agent import CopilotChain

    chain = CopilotChain()
    result = chain.run(query="travel policy", role="Employee")
    assert "latency_ms" in result
    assert isinstance(result["latency_ms"], int)
    assert result["latency_ms"] > 0


def test_chain_tools_used_empty_for_basic_rag():
    """Basic RAG chain has empty tools_used list."""
    from app.rag.agent import CopilotChain

    chain = CopilotChain()
    result = chain.run(query="travel policy", role="Employee")
    assert result["tools_used"] == []
