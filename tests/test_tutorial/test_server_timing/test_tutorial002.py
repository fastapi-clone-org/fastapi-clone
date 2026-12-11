from fastapi.server_timing import parse_dur_ms
from fastapi.testclient import TestClient

from docs_src.server_timing.tutorial002_py310 import app

client = TestClient(app)


def test_custom_metric_name():
    response = client.get("/items/")
    assert response.status_code == 200, response.text
    header = response.headers["server-timing"]
    assert parse_dur_ms(header, "fastapi") is not None
    assert parse_dur_ms(header, "app") is None
