from fastapi.testclient import TestClient

from docs_src.maintenance.tutorial002_py310 import app

client = TestClient(app)


def test_disabled_returns_items():
    response = client.get("/items/")
    assert response.status_code == 200, response.text
    assert response.json() == [{"name": "Plumbus"}]
