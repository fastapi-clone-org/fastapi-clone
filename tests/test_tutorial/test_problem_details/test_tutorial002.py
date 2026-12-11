from fastapi.testclient import TestClient

from docs_src.problem_details.tutorial002_py310 import app

client = TestClient(app)


def test_create_item():
    response = client.post("/items/", json={"name": "Foo", "price": 1.5})
    assert response.status_code == 200, response.text
    assert response.json() == {"name": "Foo", "price": 1.5}


def test_validation_problem_details():
    response = client.post("/items/", json={"name": "Foo"})
    assert response.status_code == 422, response.text
    body = response.json()
    assert response.headers["content-type"].startswith("application/problem+json")
    assert body["title"] == "Unprocessable Entity"
    assert body["detail"] == "Request validation failed"
    assert body["instance"] == "/items/"
    assert body["errors"]
