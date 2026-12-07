from fastapi import FastAPI, Request
from fastapi.middleware.trace_context import TraceContextMiddleware
from fastapi.testclient import TestClient
from fastapi.trace_ids import parse_span_id, parse_trace_id, parse_trace_ids

VALID = "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01"

app = FastAPI()
app.add_middleware(TraceContextMiddleware)


@app.get("/ids")
def read_ids(request: Request):
    return {
        "traceparent": request.state.traceparent,
        "trace_id": request.state.trace_id,
        "span_id": request.state.span_id,
        "tracestate": request.state.tracestate,
    }


client = TestClient(app)


def test_generated_ids_match_traceparent():
    response = client.get("/ids")
    assert response.status_code == 200, response.text
    body = response.json()
    traceparent = body["traceparent"]
    parts = parse_trace_ids(traceparent)
    assert body["trace_id"] == parts.trace_id == parse_trace_id(traceparent)
    assert body["span_id"] == parts.span_id == parse_span_id(traceparent)
    assert body["tracestate"] is None
    assert response.headers["traceparent"] == traceparent
    assert "tracestate" not in response.headers


def test_reused_ids_match_incoming_header():
    response = client.get(
        "/ids",
        headers={"traceparent": VALID, "tracestate": "congo=t61rcWkgMzE"},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["traceparent"] == VALID
    assert body["trace_id"] == "0af7651916cd43dd8448eb211c80319c"
    assert body["span_id"] == "b7ad6b7169203331"
    assert body["tracestate"] == "congo=t61rcWkgMzE"
    assert response.headers["traceparent"] == VALID
    assert response.headers["tracestate"] == "congo=t61rcWkgMzE"


def test_multiple_tracestate_members_are_copied():
    value = "rojo=00f067aa0ba902b7,congo=t61rcWkgMzE"
    response = client.get(
        "/ids",
        headers={"traceparent": VALID, "tracestate": value},
    )
    assert response.json()["tracestate"] == value
    assert response.headers["tracestate"] == value
