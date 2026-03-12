from fastapi.testclient import TestClient


def get_client():
    from app.main import app
    return TestClient(app)


def test_health_check_returns_ok():
    """GET /health returns 200 with status ok."""
    client = get_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_root_serves_index_page():
    """GET / returns 200 with HTML containing app title."""
    client = get_client()
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Ops Policy &amp; Procurement Copilot" in response.text or "Ops Policy & Procurement Copilot" in response.text


def test_static_files_served():
    """GET /static/index.html returns 200 with HTML content."""
    client = get_client()
    response = client.get("/static/index.html")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_cors_headers_present():
    """Request with Origin header gets CORS headers in response."""
    client = get_client()
    response = client.options(
        "/health",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert "access-control-allow-origin" in response.headers
