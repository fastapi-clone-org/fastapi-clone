from fastapi.server_timing import parse_dur_ms
from fastapi.testclient import TestClient

from docs_src.server_timing.tutorial004_py310 import app

client = TestClient(app)


def test_appends_db_metric():
    response = client.get("/query/")
    assert response.status_code == 200, response.text
    header = response.headers["server-timing"]
    assert parse_dur_ms(header, "db") == 12.5
    assert parse_dur_ms(header, "app") is not None
    assert header.startswith("db;dur=12.500, app;dur=")
