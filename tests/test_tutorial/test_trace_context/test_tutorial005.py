from fastapi.testclient import TestClient

from docs_src.trace_context.tutorial005_py310 import app

client = TestClient(app)


def test_plain_app_has_no_traceparent():
    response = client.get("/plain")
    assert response.status_code == 200, response.text
    assert response.json() == {"headers": "no-trace-middleware"}
    assert "traceparent" not in response.headers
    assert "tracestate" not in response.headers
