from fastapi.testclient import TestClient

from docs_src.access_log.tutorial003_py310 import app

client = TestClient(app)


def test_items():
    response = client.get("/items/")
    assert response.status_code == 200, response.text
    assert response.json() == [{"item_id": "Foo"}]
