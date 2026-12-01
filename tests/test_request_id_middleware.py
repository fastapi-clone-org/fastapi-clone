import re
import uuid

from fastapi import FastAPI, Request
from fastapi.middleware.request_id import RequestIDMiddleware
from fastapi.testclient import TestClient

UUID4_PATTERN = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$",
    re.IGNORECASE,
)

app = FastAPI()
app.add_middleware(RequestIDMiddleware)


@app.get("/request-id")
def read_request_id(request: Request):
    return {"request_id": request.state.request_id}


client = TestClient(app)


def _assert_generated_uuid4(value: str) -> None:
    assert UUID4_PATTERN.fullmatch(value)
    parsed = uuid.UUID(value, version=4)
    assert str(parsed) == value.lower()


def test_reuses_valid_client_request_id():
    request_id = "client-req.123_abc"
    response = client.get("/request-id", headers={"X-Request-ID": request_id})
    assert response.status_code == 200, response.text
    assert response.headers["x-request-id"] == request_id
    assert response.json() == {"request_id": request_id}


def test_reuses_request_id_at_length_boundaries():
    short_id = "a"
    long_id = "A" * 128
    short_response = client.get("/request-id", headers={"X-Request-ID": short_id})
    long_response = client.get("/request-id", headers={"X-Request-ID": long_id})
    assert short_response.headers["x-request-id"] == short_id
    assert short_response.json() == {"request_id": short_id}
    assert long_response.headers["x-request-id"] == long_id
    assert long_response.json() == {"request_id": long_id}


def test_generates_uuid4_when_header_missing():
    response = client.get("/request-id")
    assert response.status_code == 200, response.text
    request_id = response.headers["x-request-id"]
    _assert_generated_uuid4(request_id)
    assert response.json() == {"request_id": request_id}


def test_generates_uuid4_when_header_empty():
    response = client.get("/request-id", headers={"X-Request-ID": ""})
    request_id = response.headers["x-request-id"]
    _assert_generated_uuid4(request_id)
    assert request_id != ""
    assert response.json() == {"request_id": request_id}


def test_generates_uuid4_when_header_too_long():
    invalid = "a" * 129
    response = client.get("/request-id", headers={"X-Request-ID": invalid})
    request_id = response.headers["x-request-id"]
    _assert_generated_uuid4(request_id)
    assert request_id != invalid
    assert response.json() == {"request_id": request_id}


def test_generates_uuid4_when_header_has_illegal_characters():
    invalid = "req id/with spaces"
    response = client.get("/request-id", headers={"X-Request-ID": invalid})
    request_id = response.headers["x-request-id"]
    _assert_generated_uuid4(request_id)
    assert request_id != invalid
    assert response.json() == {"request_id": request_id}


def test_includes_request_id_on_error_responses():
    response = client.get("/missing")
    assert response.status_code == 404
    _assert_generated_uuid4(response.headers["x-request-id"])
