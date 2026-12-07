from fastapi.testclient import TestClient

from docs_src.trace_context.tutorial003_an_py310 import app

client = TestClient(app)

VALID = "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01"


def test_annotated_trace_ids():
    response = client.get("/trace", headers={"traceparent": VALID})
    assert response.status_code == 200, response.text
    assert response.json()["trace_id"] == "0af7651916cd43dd8448eb211c80319c"
    assert response.json()["span_id"] == "b7ad6b7169203331"
