from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_po_lookup_returns_correct_data():
    """GET /erp/po/PO-10481 returns correct PO data."""
    response = client.get("/erp/po/PO-10481")
    assert response.status_code == 200
    data = response.json()
    assert data["po_number"] == "PO-10481"
    assert data["amount_usd"] == 87500.0
    assert data["requestor"] == "Jane Kim"
    assert data["vendor_id"] == "V-201"


def test_vendor_lookup_returns_correct_data():
    """GET /erp/vendor/V-201 returns correct vendor data."""
    response = client.get("/erp/vendor/V-201")
    assert response.status_code == 200
    data = response.json()
    assert data["vendor_name"] == "Vendor Orion"
    assert data["risk_tier"] == "medium"


def test_approver_chain_returns_correct_data():
    """GET /org/approver_chain?requestor=Jane Kim returns correct chain."""
    response = client.get("/org/approver_chain", params={"requestor": "Jane Kim"})
    assert response.status_code == 200
    data = response.json()
    assert data["manager"] == "Tom Chen"
    assert data["director"] == "Sarah Patel"
    assert data["vp"] == "Michael Torres"


def test_unknown_po_returns_404():
    """GET /erp/po/PO-99999 returns 404."""
    response = client.get("/erp/po/PO-99999")
    assert response.status_code == 404


def test_unknown_vendor_returns_404():
    """GET /erp/vendor/V-999 returns 404."""
    response = client.get("/erp/vendor/V-999")
    assert response.status_code == 404


def test_unknown_requestor_returns_404():
    """GET /org/approver_chain?requestor=Unknown returns 404."""
    response = client.get("/org/approver_chain", params={"requestor": "Unknown Person"})
    assert response.status_code == 404


def test_po_response_matches_schema():
    """PO response has all POData fields."""
    response = client.get("/erp/po/PO-30100")
    data = response.json()
    assert data["sole_source"] is True
    assert data["amount_usd"] == 150000.0
    assert data["contains_technical_data"] is True
