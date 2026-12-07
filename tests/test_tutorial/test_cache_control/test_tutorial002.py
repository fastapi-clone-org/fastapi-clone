from fastapi.http_date import is_valid_http_date
from fastapi.testclient import TestClient

from docs_src.cache_control.tutorial002_py310 import app

client = TestClient(app)


def test_custom_max_age_app_still_sets_date():
    response = client.get("/catalog/")
    assert response.status_code == 200, response.text
    assert response.json() == [{"sku": "plumbus"}]
    assert is_valid_http_date(response.headers["date"])
    assert response.headers["x-cache-status"] == "MISS"
