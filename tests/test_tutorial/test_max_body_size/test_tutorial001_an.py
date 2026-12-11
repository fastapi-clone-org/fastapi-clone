from fastapi.testclient import TestClient

from docs_src.max_body_size.tutorial001_an_py310 import app

client = TestClient(app)


def test_annotated_upload():
    response = client.post("/upload/", content=b"hello")
    assert response.status_code == 200, response.text
    assert response.json()["bytes"] == 5
