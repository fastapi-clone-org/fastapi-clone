import pytest
from fastapi import FastAPI, Request
from fastapi.max_body_size import TOO_LARGE_DETAIL
from fastapi.middleware.max_body_size import MaxBodySizeMiddleware


def _http_scope(method: str = "POST", path: str = "/upload/", extra_headers=None):
    headers = [(b"host", b"testserver")]
    if extra_headers:
        headers.extend(extra_headers)
    return {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": path,
        "raw_path": path.encode(),
        "query_string": b"",
        "headers": headers,
        "client": ("testclient", 50000),
        "server": ("testserver", 80),
    }


async def _collect_response(app, scope: dict, messages: list[dict]) -> tuple[int, bytes, list[tuple[bytes, bytes]]]:
    queue = list(messages)

    async def receive() -> dict:
        if queue:
            return queue.pop(0)
        return {"type": "http.disconnect"}

    status = 0
    body = b""
    headers: list[tuple[bytes, bytes]] = []

    async def send(message: dict) -> None:
        nonlocal status, body, headers
        if message["type"] == "http.response.start":
            status = message["status"]
            headers = list(message.get("headers", []))
        elif message["type"] == "http.response.body":
            body += message.get("body", b"")

    await app(scope, receive, send)
    return status, body, headers


@pytest.mark.anyio
async def test_missing_content_length_counts_chunks():
    inner = FastAPI()

    @inner.post("/upload/")
    async def upload(request: Request):
        payload = await request.body()
        return {"bytes": len(payload)}

    app = MaxBodySizeMiddleware(inner, max_body_bytes=8)
    status, body, _headers = await _collect_response(
        app,
        _http_scope(),
        [
            {"type": "http.request", "body": b"abcd", "more_body": True},
            {"type": "http.request", "body": b"efghij", "more_body": False},
        ],
    )
    assert status == 413
    assert TOO_LARGE_DETAIL.encode() in body


@pytest.mark.anyio
async def test_missing_content_length_allows_small_chunks():
    inner = FastAPI()

    @inner.post("/upload/")
    async def upload(request: Request):
        payload = await request.body()
        return {"bytes": len(payload)}

    app = MaxBodySizeMiddleware(inner, max_body_bytes=16)
    status, body, _headers = await _collect_response(
        app,
        _http_scope(),
        [
            {"type": "http.request", "body": b"abcd", "more_body": True},
            {"type": "http.request", "body": b"ef", "more_body": False},
        ],
    )
    assert status == 200
    assert b'"bytes":6' in body or b'"bytes": 6' in body


@pytest.mark.anyio
async def test_options_is_not_limited():
    inner = FastAPI()

    @inner.options("/upload/")
    async def options_upload():
        return {"ok": True}

    app = MaxBodySizeMiddleware(inner, max_body_bytes=1)
    status, _body, _headers = await _collect_response(
        app,
        _http_scope(method="OPTIONS"),
        [{"type": "http.request", "body": b"", "more_body": False}],
    )
    assert status == 200
