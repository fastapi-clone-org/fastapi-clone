from fastapi import FastAPI, Request
from fastapi.middleware.trace_context import TraceContextMiddleware
from fastapi.testclient import TestClient

VALID = "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01"
TRACESTATE = "vendorname=opaque-value"

app = FastAPI()
app.add_middleware(TraceContextMiddleware)


@app.get("/trace")
def read_trace(request: Request):
    return {
        "trace_id": request.state.trace_id,
        "span_id": request.state.span_id,
        "tracestate": request.state.tracestate,
    }


client = TestClient(app)

plain_app = FastAPI()


@plain_app.get("/plain")
def read_plain(request: Request):
    return {
        "has_traceparent": hasattr(request.state, "traceparent"),
        "has_trace_id": hasattr(request.state, "trace_id"),
        "has_span_id": hasattr(request.state, "span_id"),
    }


plain_client = TestClient(plain_app)


def test_trace_id_and_span_id_from_header():
    response = client.get("/trace", headers={"traceparent": VALID})
    assert response.status_code == 200, response.text
    assert response.json()["trace_id"] == "0af7651916cd43dd8448eb211c80319c"
    assert response.json()["span_id"] == "b7ad6b7169203331"
    assert response.headers["traceparent"] == VALID


def test_valid_tracestate_is_copied():
    response = client.get(
        "/trace",
        headers={"traceparent": VALID, "tracestate": TRACESTATE},
    )
    assert response.status_code == 200, response.text
    assert response.json()["tracestate"] == TRACESTATE
    assert response.headers["tracestate"] == TRACESTATE


def test_invalid_tracestate_is_omitted():
    response = client.get(
        "/trace",
        headers={"traceparent": VALID, "tracestate": "NOT VALID"},
    )
    assert response.status_code == 200, response.text
    assert response.json()["tracestate"] is None
    assert "tracestate" not in response.headers


def test_missing_tracestate_is_omitted():
    response = client.get("/trace", headers={"traceparent": VALID})
    assert response.json()["tracestate"] is None
    assert "tracestate" not in response.headers


def test_app_without_middleware_has_no_trace_state():
    response = plain_client.get("/plain", headers={"traceparent": VALID})
    assert response.status_code == 200, response.text
    assert "traceparent" not in response.headers
    assert "tracestate" not in response.headers
    assert response.json() == {
        "has_traceparent": False,
        "has_trace_id": False,
        "has_span_id": False,
    }
