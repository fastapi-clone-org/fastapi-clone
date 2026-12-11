from fastapi.server_timing import parse_dur_ms
from fastapi.testclient import TestClient

from docs_src.server_timing.tutorial001_py310 import app

client = TestClient(app)


def test_items_include_app_metric():
    response = client.get("/items/")
    assert response.status_code == 200, response.text
    assert response.json() == [{"name": "Plumbus"}]
    header = response.headers["server-timing"]
    assert parse_dur_ms(header, "app") is not None
    assert header.startswith("app;dur=")
