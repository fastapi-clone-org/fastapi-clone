from fastapi.testclient import TestClient
from inline_snapshot import snapshot

from docs_src.rate_limit.tutorial001 import app

client = TestClient(app)


def test_items_include_rate_limit_headers():
    response = client.get("/items/", headers={"X-Client-ID": "docs-client"})
    assert response.status_code == 200, response.text
    assert response.json() == [{"item_id": "Foo"}]
    assert response.headers["x-ratelimit-limit"] == "60"
    assert response.headers["x-ratelimit-remaining"] == "59"
    assert response.headers["x-ratelimit-reset"].isdigit()


def test_excluded_openapi_has_no_rate_limit_headers():
    response = client.get("/openapi.json")
    assert response.status_code == 200, response.text
    assert "x-ratelimit-limit" not in response.headers
    assert "retry-after" not in response.headers


def test_openapi_schema():
    response = client.get("/openapi.json")
    assert response.status_code == 200, response.text
    assert response.json() == snapshot(
        {
            "openapi": "3.1.0",
            "info": {"title": "FastAPI", "version": "0.1.0"},
            "paths": {
                "/items/": {
                    "get": {
                        "summary": "Read Items",
                        "operationId": "read_items_items__get",
                        "responses": {
                            "200": {
                                "description": "Successful Response",
                                "content": {"application/json": {"schema": {}}},
                            }
                        },
                    }
                }
            },
        }
    )
