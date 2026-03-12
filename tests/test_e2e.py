"""End-to-end acceptance tests for the Ops Policy & Procurement Copilot.

These tests exercise the full stack via FastAPI TestClient and require:
- ChromaDB populated with documents (run scripts/ingest.py first)
- OpenAI API key configured in .env
"""
import json
import os

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_policy_qa_with_citations():
    """AC1: Policy Q&A — Employee asks about travel reimbursement, answer cites DOC-003."""
    response = client.post("/api/chat", json={
        "query": "What is the mileage reimbursement rate?",
        "role": "Employee",
    })
    assert response.status_code == 200
    data = response.json()
    assert len(data["answer"]) > 0
    assert "DOC-003" in data["answer"] or any(
        c["doc_id"] == "DOC-003" for c in data["citations"]
    )


def test_tool_augmented_po_query():
    """AC2: PO query — Procurement asks about PO-10481, uses erp_po_lookup tool."""
    response = client.post("/api/chat", json={
        "query": "Who needs to approve PO-10481 for $87,500?",
        "role": "Procurement",
    })
    assert response.status_code == 200
    data = response.json()
    tool_names = [t["tool"] for t in data["tools_used"]]
    assert "erp_po_lookup" in tool_names
    assert len(data["answer"]) > 0


def test_role_filtering_employee_cannot_see_cui():
    """AC3a: Employee cannot access DOC-002 (cui-ish, supplier cybersecurity)."""
    response = client.post("/api/chat", json={
        "query": "What are the supplier cybersecurity assessment requirements?",
        "role": "Employee",
    })
    assert response.status_code == 200
    data = response.json()
    cited_docs = {c["doc_id"] for c in data["citations"]}
    assert "DOC-002" not in cited_docs
    assert "DOC-002" not in data["answer"]


def test_role_filtering_legal_can_see_cui():
    """AC3b: Legal can access DOC-002."""
    response = client.post("/api/chat", json={
        "query": "What are the supplier cybersecurity assessment requirements?",
        "role": "Legal",
    })
    assert response.status_code == 200
    data = response.json()
    assert "DOC-002" in data["answer"] or any(
        c["doc_id"] == "DOC-002" for c in data["citations"]
    )


def test_logging_captures_request():
    """AC4: Every chat request is logged to logs/copilot.log."""
    unique_query = "E2E logging test record retention policy 98765"
    response = client.post("/api/chat", json={
        "query": unique_query,
        "role": "Employee",
    })
    assert response.status_code == 200

    log_path = "logs/copilot.log"
    assert os.path.exists(log_path), "Log file does not exist"
    with open(log_path, "r") as f:
        log_content = f.read()
    assert unique_query in log_content
