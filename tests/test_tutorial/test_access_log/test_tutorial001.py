import json
import logging

from fastapi.testclient import TestClient

from docs_src.access_log.tutorial001_py310 import app

client = TestClient(app)


def test_items(caplog):
    caplog.set_level(logging.INFO, logger="fastapi")
    response = client.get("/items/")
    assert response.status_code == 200, response.text
    assert response.json() == [{"item_id": "Foo"}]
    messages = [
        record.getMessage()
        for record in caplog.records
        if record.name == "fastapi" and record.getMessage().startswith("{")
    ]
    assert messages
    payload = json.loads(messages[-1])
    assert payload["method"] == "GET"
    assert payload["path"] == "/items/"
    assert payload["status_code"] == 200
    assert "duration_ms" in payload
    assert "request_id" in payload
