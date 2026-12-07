from fastapi.http_date import is_valid_http_date
from fastapi.testclient import TestClient

from docs_src.cache_control.tutorial003_py310 import app

client = TestClient(app)


def test_post_includes_date():
    response = client.post("/items/")
    assert response.status_code == 200, response.text
    assert response.json() == {"ok": True}
    assert is_valid_http_date(response.headers["date"])
    assert response.headers["x-cache-status"] == "MISS"


def test_private_route_includes_cache_status():
    response = client.get("/private/")
    assert response.status_code == 200, response.text
    assert response.json() == {"secret": True}
    assert response.headers["x-cache-status"] == "MISS"
