from fastapi.testclient import TestClient

from docs_src.problem_details.tutorial001_an_py310 import app

client = TestClient(app)


def test_annotated_not_found():
    response = client.get("/items/bar")
    assert response.status_code == 404
    assert response.json()["instance"] == "/items/bar"
    assert response.json()["title"] == "Not Found"
