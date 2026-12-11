from fastapi.testclient import TestClient

from docs_src.trace_context.tutorial001_py310 import app

client = TestClient(app)

VALID = "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01"


def test_items_exposes_traceparent():
    response = client.get("/items/", headers={"traceparent": VALID})
    assert response.status_code == 200, response.text
    assert response.json() == {"traceparent": VALID}
    assert response.headers["traceparent"] == VALID
