from fastapi.testclient import TestClient

from docs_src.maintenance.tutorial003_py310 import app

client = TestClient(app)


def test_items_are_blocked():
    response = client.get("/items/")
    assert response.status_code == 503, response.text
    assert "retry-after" in response.headers


def test_health_is_allowed():
    response = client.get("/health")
    assert response.status_code == 200, response.text
    assert response.json() == {"status": "ok"}
