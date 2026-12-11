import re

from fastapi import FastAPI, Request
from fastapi.middleware.trace_context import TraceContextMiddleware
from fastapi.testclient import TestClient

VALID = "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01"
TRACEPARENT_PATTERN = re.compile(
    r"^00-[0-9a-f]{32}-[0-9a-f]{16}-[0-9a-f]{2}$"
)

app = FastAPI()
app.add_middleware(TraceContextMiddleware)


@app.get("/items")
def read_items(request: Request):
    return {"traceparent": request.state.traceparent}


client = TestClient(app)


def test_reuses_valid_traceparent():
    response = client.get("/items", headers={"traceparent": VALID})
    assert response.status_code == 200, response.text
    assert response.json() == {"traceparent": VALID}
    assert response.headers["traceparent"] == VALID


def test_generates_traceparent_when_header_missing():
    response = client.get("/items")
    assert response.status_code == 200, response.text
    value = response.json()["traceparent"]
    assert TRACEPARENT_PATTERN.fullmatch(value)
    assert response.headers["traceparent"] == value
    assert value != VALID


def test_generates_traceparent_when_header_invalid():
    response = client.get("/items", headers={"traceparent": "not-valid"})
    assert response.status_code == 200, response.text
    value = response.json()["traceparent"]
    assert TRACEPARENT_PATTERN.fullmatch(value)
    assert value != "not-valid"
    assert response.headers["traceparent"] == value


def test_state_matches_response_header():
    response = client.get("/items")
    assert response.json()["traceparent"] == response.headers["traceparent"]


def test_404_includes_traceparent():
    response = client.get("/missing")
    assert response.status_code == 404
    assert TRACEPARENT_PATTERN.fullmatch(response.headers["traceparent"])
