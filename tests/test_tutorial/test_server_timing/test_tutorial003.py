from fastapi.server_timing import parse_dur_ms
from fastapi.testclient import TestClient

from docs_src.server_timing.tutorial003_py310 import app

client = TestClient(app)


def test_items_are_timed():
    response = client.get("/items/")
    assert response.status_code == 200, response.text
    assert parse_dur_ms(response.headers["server-timing"], "app") is not None


def test_health_is_excluded():
    response = client.get("/health")
    assert response.status_code == 200, response.text
    assert response.json() == {"status": "ok"}
    assert "server-timing" not in response.headers
