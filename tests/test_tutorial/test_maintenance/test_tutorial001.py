from fastapi.testclient import TestClient

from docs_src.maintenance.tutorial001_py310 import app

client = TestClient(app)


def test_items_are_in_maintenance():
    response = client.get("/items/")
    assert response.status_code == 503, response.text


def test_health_stays_up():
    response = client.get("/health")
    assert response.status_code == 200, response.text
    assert response.json() == {"status": "ok"}
