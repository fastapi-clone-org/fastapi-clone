from fastapi.testclient import TestClient

from docs_src.maintenance.tutorial001_an_py310 import app

client = TestClient(app)


def test_annotated_items_are_in_maintenance():
    response = client.get("/items/")
    assert response.status_code == 503, response.text
