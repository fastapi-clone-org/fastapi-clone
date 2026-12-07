from fastapi.testclient import TestClient

from docs_src.trace_context.tutorial006_py310 import app

client = TestClient(app)

VALID = "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01"


def test_sampled_flags_from_header():
    response = client.get("/sampled", headers={"traceparent": VALID})
    assert response.status_code == 200, response.text
    assert response.json()["flags"] == "01"
    assert response.json()["trace_id"] == "0af7651916cd43dd8448eb211c80319c"


def test_generated_trace_is_sampled_by_default():
    response = client.get("/sampled")
    assert response.status_code == 200, response.text
    assert response.json()["flags"] == "01"
    assert len(response.json()["trace_id"]) == 32
