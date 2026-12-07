from fastapi.testclient import TestClient

from docs_src.trace_context.tutorial004_py310 import app

client = TestClient(app)


def test_tracestate_passthrough():
    response = client.get("/vendor", headers={"tracestate": "vendorname=opaque-value"})
    assert response.status_code == 200, response.text
    assert response.json()["tracestate"] == "vendorname=opaque-value"
    assert response.headers["tracestate"] == "vendorname=opaque-value"


def test_invalid_tracestate_dropped():
    response = client.get("/vendor", headers={"tracestate": "NOT VALID"})
    assert response.status_code == 200, response.text
    assert response.json()["tracestate"] is None
    assert "tracestate" not in response.headers
