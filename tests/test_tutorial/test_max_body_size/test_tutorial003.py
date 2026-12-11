from fastapi.max_body_size import TOO_LARGE_DETAIL
from fastapi.testclient import TestClient

from docs_src.max_body_size.tutorial003_py310 import app

client = TestClient(app)


def test_upload_is_limited():
    response = client.post("/upload/", content=b"x" * 17)
    assert response.status_code == 413, response.text
    assert response.json() == {"detail": TOO_LARGE_DETAIL}


def test_ingest_is_excluded():
    response = client.post("/ingest/", content=b"x" * 32)
    assert response.status_code == 200, response.text
    assert response.json() == {"bytes": 32}


def test_health_get_is_not_limited():
    response = client.get("/health")
    assert response.status_code == 200, response.text
    assert response.json() == {"status": "ok"}
