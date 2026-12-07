from fastapi.http_date import is_valid_http_date
from fastapi.testclient import TestClient

from docs_src.cache_control.tutorial001_py310 import app

client = TestClient(app)


def test_items_include_date_and_cache_status():
    response = client.get("/items/")
    assert response.status_code == 200, response.text
    assert response.json() == [{"name": "Plumbus"}]
    assert is_valid_http_date(response.headers["date"])
    assert response.headers["x-cache-status"] == "MISS"
    assert "Accept" in response.headers["vary"]
