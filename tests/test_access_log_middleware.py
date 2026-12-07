import json
import logging
import re
import uuid

from fastapi import FastAPI
from fastapi.middleware.access_log import AccessLogMiddleware
from fastapi.testclient import TestClient

UUID4_PATTERN = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$",
    re.IGNORECASE,
)

app = FastAPI()
app.add_middleware(AccessLogMiddleware)


@app.get("/items")
def read_items():
    return {"items": []}


client = TestClient(app)


def _records(caplog) -> list[dict]:
    lines = [
        record.getMessage()
        for record in caplog.records
        if record.name == "fastapi" and record.getMessage().startswith("{")
    ]
    return [json.loads(line) for line in lines]


def test_200_emits_json_access_log(caplog):
    caplog.set_level(logging.INFO, logger="fastapi")
    response = client.get("/items")
    assert response.status_code == 200
    assert response.json() == {"items": []}
    records = _records(caplog)
    assert len(records) == 1
    record = records[0]
    assert record["method"] == "GET"
    assert record["path"] == "/items"
    assert record["status_code"] == 200
    assert isinstance(record["duration_ms"], int | float)
    assert record["duration_ms"] >= 0


def test_404_emits_json_access_log(caplog):
    caplog.set_level(logging.INFO, logger="fastapi")
    response = client.get("/missing")
    assert response.status_code == 404
    records = _records(caplog)
    assert len(records) == 1
    record = records[0]
    assert record["method"] == "GET"
    assert record["path"] == "/missing"
    assert record["status_code"] == 404
    assert "duration_ms" in record
    assert "request_id" in record


def test_reuses_valid_request_id(caplog):
    caplog.set_level(logging.INFO, logger="fastapi")
    response = client.get("/items", headers={"X-Request-ID": "client-log.1"})
    assert response.status_code == 200
    record = _records(caplog)[-1]
    assert record["request_id"] == "client-log.1"


def test_generates_uuid4_when_request_id_missing(caplog):
    caplog.set_level(logging.INFO, logger="fastapi")
    client.get("/items")
    record = _records(caplog)[-1]
    assert UUID4_PATTERN.fullmatch(record["request_id"])
    uuid.UUID(record["request_id"], version=4)


def test_generates_uuid4_when_request_id_invalid(caplog):
    caplog.set_level(logging.INFO, logger="fastapi")
    client.get("/items", headers={"X-Request-ID": "not a valid id"})
    record = _records(caplog)[-1]
    assert record["request_id"] != "not a valid id"
    assert UUID4_PATTERN.fullmatch(record["request_id"])
