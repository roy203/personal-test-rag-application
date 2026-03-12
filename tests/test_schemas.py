import pytest
from pydantic import ValidationError


def test_chat_request_valid_roles():
    """ChatRequest accepts valid roles."""
    from app.models.schemas import ChatRequest

    for role in ["Employee", "Procurement", "Finance", "Legal"]:
        req = ChatRequest(query="test question", role=role)
        assert req.role == role


def test_chat_request_invalid_role():
    """ChatRequest rejects invalid roles with a validation error."""
    from app.models.schemas import ChatRequest

    with pytest.raises(ValidationError) as exc_info:
        ChatRequest(query="test question", role="InvalidRole")
    assert "role" in str(exc_info.value).lower()


def test_chat_response_serializes():
    """ChatResponse serializes correctly with citations and tools_used."""
    from app.models.schemas import ChatResponse, Citation, ToolUsage

    citation = Citation(
        doc_id="DOC-001",
        title="Procurement Policy",
        section="Approval thresholds",
        excerpt="$10k–$100k: Director",
    )
    tool = ToolUsage(
        tool="erp_po_lookup",
        params={"po_number": "PO-10481"},
        fields_used=["amount_usd", "requestor"],
    )
    response = ChatResponse(
        answer="Director approval is needed.",
        citations=[citation],
        tools_used=[tool],
        latency_ms=1230,
    )
    data = response.model_dump()
    assert data["answer"] == "Director approval is needed."
    assert len(data["citations"]) == 1
    assert data["citations"][0]["doc_id"] == "DOC-001"
    assert len(data["tools_used"]) == 1
    assert data["tools_used"][0]["tool"] == "erp_po_lookup"
    assert data["latency_ms"] == 1230


def test_po_data_round_trip():
    """POData round-trips through dict conversion."""
    from app.models.schemas import POData

    po_dict = {
        "po_number": "PO-10481",
        "requestor": "Jane Kim",
        "vendor_id": "V-201",
        "amount_usd": 87500.00,
        "commodity": "machined parts",
        "sole_source": False,
        "has_quotes": True,
        "contains_technical_data": False,
    }
    po = POData(**po_dict)
    assert po.model_dump() == po_dict


def test_vendor_data_round_trip():
    """VendorData round-trips through dict conversion."""
    from app.models.schemas import VendorData

    vendor_dict = {
        "vendor_id": "V-201",
        "vendor_name": "Vendor Orion",
        "risk_tier": "medium",
        "country_of_origin": "US",
        "is_new_supplier": False,
    }
    vendor = VendorData(**vendor_dict)
    assert vendor.model_dump() == vendor_dict


def test_vendor_data_validates_risk_tier():
    """VendorData rejects invalid risk_tier values."""
    from app.models.schemas import VendorData

    with pytest.raises(ValidationError):
        VendorData(
            vendor_id="V-999",
            vendor_name="Bad Vendor",
            risk_tier="extreme",
            country_of_origin="US",
            is_new_supplier=False,
        )


def test_approver_chain_round_trip():
    """ApproverChain round-trips through dict conversion."""
    from app.models.schemas import ApproverChain

    chain_dict = {
        "requestor": "Jane Kim",
        "manager": "Tom Chen",
        "director": "Sarah Patel",
        "vp": "Michael Torres",
    }
    chain = ApproverChain(**chain_dict)
    assert chain.model_dump() == chain_dict


def test_document_metadata_round_trip():
    """DocumentMetadata round-trips through dict conversion."""
    from app.models.schemas import DocumentMetadata

    meta_dict = {
        "doc_id": "DOC-001",
        "title": "Procurement Policy",
        "version_date": "2025-11",
        "classification": "internal",
        "allowed_roles": ["Procurement", "Finance", "Legal"],
    }
    meta = DocumentMetadata(**meta_dict)
    assert meta.model_dump() == meta_dict
