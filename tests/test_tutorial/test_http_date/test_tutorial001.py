from fastapi.http_date import is_valid_http_date
from fastapi.testclient import TestClient

from docs_src.http_date.tutorial001_py310 import app

client = TestClient(app)


def test_now_sets_http_date():
    response = client.get("/now/")
    assert response.status_code == 200, response.text
    assert is_valid_http_date(response.headers["date"])
