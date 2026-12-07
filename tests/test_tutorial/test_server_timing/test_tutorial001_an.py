from fastapi.server_timing import parse_dur_ms
from fastapi.testclient import TestClient

from docs_src.server_timing.tutorial001_an_py310 import app

client = TestClient(app)


def test_annotated_items_include_app_metric():
    response = client.get("/items/")
    assert response.status_code == 200, response.text
    assert parse_dur_ms(response.headers["server-timing"], "app") is not None
