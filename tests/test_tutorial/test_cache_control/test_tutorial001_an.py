from fastapi.http_date import is_valid_http_date
from fastapi.testclient import TestClient

from docs_src.cache_control.tutorial001_an_py310 import app

client = TestClient(app)


def test_annotated_items():
    response = client.get("/items/")
    assert response.status_code == 200, response.text
    assert is_valid_http_date(response.headers["date"])
    assert response.headers["x-cache-status"] == "MISS"
