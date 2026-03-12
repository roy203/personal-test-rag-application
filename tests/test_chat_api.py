import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_chat_endpoint_returns_response():
    """POST /api/chat returns 200 with answer and citations."""
    response = client.post("/api/chat", json={
        "query": "What is the mileage reimbursement policy?",
        "role": "Employee",
    })
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert len(data["answer"]) > 0
    assert "citations" in data
    assert "tools_used" in data
    assert "latency_ms" in data


def test_chat_invalid_role_returns_422():
    """POST /api/chat with invalid role returns 422."""
    response = client.post("/api/chat", json={
        "query": "test question",
        "role": "Admin",
    })
    assert response.status_code == 422


def test_chat_response_matches_schema():
    """Response body has correct types matching ChatResponse schema."""
    response = client.post("/api/chat", json={
        "query": "What are the approval thresholds?",
        "role": "Procurement",
    })
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data["answer"], str)
    assert isinstance(data["citations"], list)
    assert isinstance(data["tools_used"], list)
    assert isinstance(data["latency_ms"], int)
    assert data["latency_ms"] > 0


def test_chat_citations_have_fields():
    """Citations in response have required fields."""
    response = client.post("/api/chat", json={
        "query": "What is the mileage reimbursement policy?",
        "role": "Employee",
    })
    data = response.json()
    for citation in data["citations"]:
        assert "doc_id" in citation
        assert "title" in citation
        assert "section" in citation
        assert "excerpt" in citation
