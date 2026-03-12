import pytest
from app.config import get_settings


@pytest.fixture(scope="module")
def retriever():
    """Create a RoleFilteredRetriever using the real ChromaDB collection."""
    from app.rag.retriever import RoleFilteredRetriever

    settings = get_settings()
    return RoleFilteredRetriever(
        chroma_persist_dir=settings.chroma_persist_dir,
        embedding_model=settings.embedding_model,
        api_key=settings.openai_api_key,
    )


def test_employee_cannot_access_cui_ish_docs(retriever):
    """Employee role should not retrieve DOC-002 (cui-ish classification)."""
    results = retriever.retrieve("supplier cybersecurity", role="Employee", top_k=10)
    doc_ids = {r["doc_id"] for r in results}
    assert "DOC-002" not in doc_ids


def test_procurement_can_access_procurement_docs(retriever):
    """Procurement role should retrieve DOC-001 chunks."""
    results = retriever.retrieve("approval thresholds for purchase orders", role="Procurement", top_k=5)
    doc_ids = {r["doc_id"] for r in results}
    assert "DOC-001" in doc_ids


def test_finance_access_scope(retriever):
    """Finance role can access DOC-001, DOC-003, DOC-004, DOC-005 but NOT DOC-002."""
    results = retriever.retrieve("procurement policy travel expense accounts payable records", role="Finance", top_k=15)
    doc_ids = {r["doc_id"] for r in results}
    assert "DOC-002" not in doc_ids


def test_results_include_full_metadata(retriever):
    """Each result contains required metadata fields."""
    results = retriever.retrieve("mileage reimbursement", role="Employee", top_k=3)
    assert len(results) > 0
    for r in results:
        assert "content" in r
        assert "doc_id" in r
        assert "title" in r
        assert "section" in r
        assert "classification" in r
        assert "score" in r


def test_empty_results_handled_gracefully(retriever):
    """Query with no matches returns empty list without errors."""
    results = retriever.retrieve("quantum entanglement in superconductors", role="Employee", top_k=3)
    assert isinstance(results, list)
