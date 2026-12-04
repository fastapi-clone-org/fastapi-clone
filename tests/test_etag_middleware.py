import hashlib

from fastapi import FastAPI
from fastapi.middleware.etag import ETagMiddleware
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

app = FastAPI()
app.add_middleware(ETagMiddleware)


@app.api_route("/items", methods=["GET", "HEAD"])
def read_items():
    return {"items": [1, 2, 3]}


@app.post("/items")
def create_item():
    return {"created": True}


@app.put("/items")
def replace_item():
    return {"replaced": True}


@app.patch("/items")
def update_item():
    return {"updated": True}


@app.delete("/items")
def delete_item():
    return {"deleted": True}


@app.get("/custom-etag")
def custom_etag():
    return JSONResponse({"ok": True}, headers={"ETag": '"custom-value"'})


client = TestClient(app)


def _strong_etag(body: bytes) -> str:
    return f'"{hashlib.sha256(body).hexdigest()}"'


def test_get_sets_strong_etag_from_body():
    response = client.get("/items")
    assert response.status_code == 200, response.text
    assert response.headers["etag"] == _strong_etag(response.content)


def test_head_sets_strong_etag():
    get_response = client.get("/items")
    response = client.head("/items")
    assert response.status_code == 200
    assert response.headers["etag"] == get_response.headers["etag"]


def test_if_none_match_returns_304():
    first = client.get("/items")
    etag = first.headers["etag"]
    response = client.get("/items", headers={"If-None-Match": etag})
    assert response.status_code == 304
    assert response.content == b""
    assert response.headers["etag"] == etag


def test_mutating_methods_do_not_set_etag():
    for method in ("post", "put", "patch", "delete"):
        response = getattr(client, method)("/items")
        assert response.status_code == 200, response.text
        assert "etag" not in response.headers


def test_404_does_not_set_etag_or_return_304():
    response = client.get("/missing")
    assert response.status_code == 404
    assert "etag" not in response.headers

    not_modified = client.get(
        "/missing",
        headers={"If-None-Match": '"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"'},
    )
    assert not_modified.status_code == 404
    assert "etag" not in not_modified.headers


def test_does_not_overwrite_route_etag():
    response = client.get("/custom-etag")
    assert response.status_code == 200, response.text
    assert response.headers["etag"] == '"custom-value"'
