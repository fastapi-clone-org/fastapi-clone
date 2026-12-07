from fastapi.testclient import TestClient

from docs_src.vary.tutorial001_py310 import app

client = TestClient(app)


def test_vary_merges_accept():
    response = client.get("/negotiate/")
    assert response.status_code == 200, response.text
    assert response.headers["vary"] == "Accept-Language, Accept"
    assert response.headers["x-cache-status"] == "MISS"
