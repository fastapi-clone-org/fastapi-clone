import re

from fastapi.testclient import TestClient

from docs_src.trace_context.tutorial002_py310 import app

client = TestClient(app)
TRACEPARENT_PATTERN = re.compile(
    r"^00-[0-9a-f]{32}-[0-9a-f]{16}-[0-9a-f]{2}$"
)


def test_health_generates_traceparent():
    response = client.get("/health")
    assert response.status_code == 200, response.text
    value = response.json()["traceparent"]
    assert response.json()["status"] == "ok"
    assert TRACEPARENT_PATTERN.fullmatch(value)
    assert response.headers["traceparent"] == value
