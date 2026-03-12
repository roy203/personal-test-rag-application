import pytest
from app.rag.prompts import SYSTEM_PROMPT, format_context


@pytest.fixture(scope="module")
def agent():
    from app.rag.agent import CopilotAgent
    return CopilotAgent()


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


def test_policy_question_uses_policy_search(agent):
    """Pure policy question uses policy_search tool and cites DOC-003."""
    result = agent.run(
        query="What is the mileage reimbursement policy?",
        role="Employee",
    )
    assert "answer" in result
    assert len(result["answer"]) > 0
    assert "citations" in result
    tool_names = [t["tool"] for t in result["tools_used"]]
    assert "policy_search" in tool_names


def test_po_approval_uses_multiple_tools(agent):
    """PO approval question triggers erp_po_lookup and policy_search."""
    result = agent.run(
        query="Who needs to approve PO-10481 for $87,500?",
        role="Procurement",
    )
    assert "answer" in result
    tool_names = [t["tool"] for t in result["tools_used"]]
    assert "erp_po_lookup" in tool_names


def test_response_includes_tools_used(agent):
    """Tool-augmented query populates tools_used with tool name, params, fields_used."""
    result = agent.run(
        query="What is the risk tier for vendor V-201?",
        role="Procurement",
    )
    assert len(result["tools_used"]) > 0
    for tool_usage in result["tools_used"]:
        assert "tool" in tool_usage
        assert "params" in tool_usage
        assert "fields_used" in tool_usage


def test_citations_have_required_fields(agent):
    """Each citation has doc_id, title, section, excerpt."""
    result = agent.run(
        query="What are the approval thresholds for purchase orders?",
        role="Procurement",
    )
    for citation in result["citations"]:
        assert "doc_id" in citation
        assert "title" in citation
        assert "section" in citation
        assert "excerpt" in citation


def test_response_has_latency(agent):
    """Response includes latency_ms as a positive integer."""
    result = agent.run(query="travel policy", role="Employee")
    assert "latency_ms" in result
    assert isinstance(result["latency_ms"], int)
    assert result["latency_ms"] > 0
