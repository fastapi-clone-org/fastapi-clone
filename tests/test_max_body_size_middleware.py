from fastapi import FastAPI, Request
from fastapi.max_body_size import DEFAULT_MAX_BODY_BYTES, TOO_LARGE_DETAIL
from fastapi.middleware.max_body_size import MaxBodySizeMiddleware
from fastapi.testclient import TestClient

app = FastAPI()
app.add_middleware(MaxBodySizeMiddleware, max_body_bytes=16)


@app.post("/upload/")
async def upload(request: Request):
    body = await request.body()
    return {"bytes": len(body)}


@app.get("/items/")
def read_items():
    return [{"name": "Plumbus"}]


@app.head("/items/")
def head_items():
    return None


client = TestClient(app)


def test_under_limit_body_is_accepted():
    response = client.post("/upload/", content=b"hello")
    assert response.status_code == 200, response.text
    assert response.json() == {"bytes": 5}


def test_empty_body_is_allowed():
    response = client.post("/upload/", content=b"")
    assert response.status_code == 200, response.text
    assert response.json() == {"bytes": 0}


def test_content_length_over_limit_returns_413():
    response = client.post(
        "/upload/",
        content=b"x",
        headers={"content-length": "100"},
    )
    assert response.status_code == 413, response.text
    assert response.headers["content-type"].startswith("application/json")
    assert response.json() == {"detail": TOO_LARGE_DETAIL}


def test_body_bytes_over_limit_returns_413():
    response = client.post("/upload/", content=b"x" * 17)
    assert response.status_code == 413, response.text
    assert response.json() == {"detail": TOO_LARGE_DETAIL}
    assert "application/json" in response.headers["content-type"]


def test_get_is_not_limited():
    response = client.get("/items/")
    assert response.status_code == 200, response.text
    assert response.json() == [{"name": "Plumbus"}]


def test_invalid_max_body_bytes_uses_default():
    fallback = FastAPI()
    fallback.add_middleware(MaxBodySizeMiddleware, max_body_bytes=0)

    @fallback.post("/upload/")
    async def upload_default(request: Request):
        body = await request.body()
        return {"bytes": len(body)}

    http = TestClient(fallback)
    response = http.post("/upload/", content=b"ok")
    assert response.status_code == 200, response.text
    assert MaxBodySizeMiddleware(fallback, max_body_bytes=-1).max_body_bytes == (
        DEFAULT_MAX_BODY_BYTES
    )
    assert MaxBodySizeMiddleware(fallback, max_body_bytes=0).max_body_bytes == (
        DEFAULT_MAX_BODY_BYTES
    )


def test_exclude_paths_skip_limit():
    excluded = FastAPI()
    excluded.add_middleware(
        MaxBodySizeMiddleware,
        max_body_bytes=16,
        exclude_paths=["/ingest/"],
    )

    @excluded.post("/ingest/")
    async def ingest(request: Request):
        body = await request.body()
        return {"bytes": len(body)}

    @excluded.post("/upload/")
    async def limited(request: Request):
        body = await request.body()
        return {"bytes": len(body)}

    http = TestClient(excluded)
    allowed = http.post("/ingest/", content=b"x" * 32)
    blocked = http.post("/upload/", content=b"x" * 32)
    assert allowed.status_code == 200, allowed.text
    assert allowed.json() == {"bytes": 32}
    assert blocked.status_code == 413
    assert blocked.json() == {"detail": TOO_LARGE_DETAIL}


def test_limit_is_per_request():
    first = client.post("/upload/", content=b"12345678")
    second = client.post("/upload/", content=b"12345678")
    assert first.status_code == 200, first.text
    assert second.status_code == 200, second.text
    assert first.json() == second.json() == {"bytes": 8}
