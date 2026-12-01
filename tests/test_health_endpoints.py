import re
import uuid

from fastapi import FastAPI
from fastapi.middleware.request_id import RequestIDMiddleware
from fastapi.testclient import TestClient

UUID4_PATTERN = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$",
    re.IGNORECASE,
)

app = FastAPI()
app.add_middleware(RequestIDMiddleware)

client = TestClient(app)


def _assert_generated_uuid4(value: str) -> None:
    assert UUID4_PATTERN.fullmatch(value)
    parsed = uuid.UUID(value, version=4)
    assert str(parsed) == value.lower()


def test_liveness_returns_ok_without_auth():
    response = client.get("/health/live")
    assert response.status_code == 200, response.text
    assert response.json() == {"status": "ok"}
    _assert_generated_uuid4(response.headers["x-request-id"])


def test_readiness_returns_ready_without_auth():
    response = client.get("/health/ready")
    assert response.status_code == 200, response.text
    assert response.json() == {"status": "ready", "checks": {"app": "ok"}}
    _assert_generated_uuid4(response.headers["x-request-id"])


def test_health_reuses_valid_client_request_id():
    request_id = "health-probe.1"
    live = client.get("/health/live", headers={"X-Request-ID": request_id})
    ready = client.get("/health/ready", headers={"X-Request-ID": request_id})
    assert live.headers["x-request-id"] == request_id
    assert ready.headers["x-request-id"] == request_id


def test_health_generates_uuid4_when_request_id_invalid():
    invalid = "not a valid id"
    response = client.get("/health/live", headers={"X-Request-ID": invalid})
    request_id = response.headers["x-request-id"]
    _assert_generated_uuid4(request_id)
    assert request_id != invalid


def test_health_routes_are_excluded_from_openapi():
    response = client.get("/openapi.json")
    assert response.status_code == 200, response.text
    paths = response.json().get("paths", {})
    assert "/health/live" not in paths
    assert "/health/ready" not in paths
