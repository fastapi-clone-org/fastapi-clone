from fastapi.max_body_size import TOO_LARGE_DETAIL
from fastapi.testclient import TestClient

from docs_src.max_body_size.tutorial002_py310 import app

client = TestClient(app)


def test_custom_limit_allows_16_bytes():
    response = client.post("/upload/", content=b"x" * 16)
    assert response.status_code == 200, response.text
    assert response.json() == {"bytes": 16}


def test_custom_limit_rejects_17_bytes():
    response = client.post("/upload/", content=b"x" * 17)
    assert response.status_code == 413, response.text
    assert response.json() == {"detail": TOO_LARGE_DETAIL}
    assert response.headers["content-type"].startswith("application/json")
