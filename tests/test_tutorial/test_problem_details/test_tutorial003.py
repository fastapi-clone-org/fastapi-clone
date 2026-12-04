from fastapi.testclient import TestClient

from docs_src.problem_details.tutorial003_py310 import app

client = TestClient(app)


def test_custom_type_uri():
    response = client.get("/items/bar")
    assert response.status_code == 404
    assert response.json()["type"] == "https://example.com/problems/not-found"
    assert response.json()["instance"] == "/items/bar"
    assert "bar" in response.json()["detail"]
