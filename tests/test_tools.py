import json
import pytest
from app.config import get_settings
from app.rag.retriever import RoleFilteredRetriever


@pytest.fixture(scope="module")
def retriever():
    settings = get_settings()
    return RoleFilteredRetriever(
        chroma_persist_dir=settings.chroma_persist_dir,
        embedding_model=settings.embedding_model,
        api_key=settings.openai_api_key,
    )


def test_erp_po_tool_returns_data(retriever):
    """erp_po_lookup tool returns PO data for known PO."""
    from app.rag.tools import get_tools

    tools = get_tools(role="Procurement", retriever=retriever)
    po_tool = next(t for t in tools if t.name == "erp_po_lookup")
    result = po_tool.invoke({"po_number": "PO-10481"})
    data = json.loads(result)
    assert data["po_number"] == "PO-10481"
    assert data["amount_usd"] == 87500.0


def test_erp_vendor_tool_returns_data(retriever):
    """erp_vendor_lookup tool returns vendor data for known vendor."""
    from app.rag.tools import get_tools

    tools = get_tools(role="Procurement", retriever=retriever)
    vendor_tool = next(t for t in tools if t.name == "erp_vendor_lookup")
    result = vendor_tool.invoke({"vendor_id": "V-201"})
    data = json.loads(result)
    assert data["vendor_name"] == "Vendor Orion"
    assert data["risk_tier"] == "medium"


def test_approver_chain_tool_returns_data(retriever):
    """approver_chain_lookup tool returns chain for known requestor."""
    from app.rag.tools import get_tools

    tools = get_tools(role="Procurement", retriever=retriever)
    chain_tool = next(t for t in tools if t.name == "approver_chain_lookup")
    result = chain_tool.invoke({"requestor": "Jane Kim"})
    data = json.loads(result)
    assert data["manager"] == "Tom Chen"
    assert data["director"] == "Sarah Patel"


def test_policy_search_tool_respects_role(retriever):
    """policy_search tool with Employee role does not return DOC-002."""
    from app.rag.tools import get_tools

    tools = get_tools(role="Employee", retriever=retriever)
    search_tool = next(t for t in tools if t.name == "policy_search")
    result = search_tool.invoke({"query": "supplier cybersecurity requirements"})
    assert "DOC-002" not in result


def test_tool_descriptions_are_informative(retriever):
    """Each tool has a non-empty description."""
    from app.rag.tools import get_tools

    tools = get_tools(role="Employee", retriever=retriever)
    assert len(tools) == 4
    for tool in tools:
        assert len(tool.description) > 20
