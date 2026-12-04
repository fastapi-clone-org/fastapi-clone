import time

from fastapi import FastAPI, RateLimitExceeded
from fastapi.middleware.rate_limit import (
    CLIENT_ID_PATTERN,
    RateLimitMiddleware,
    resolve_client_key,
)
from fastapi.testclient import TestClient
from starlette.requests import Request

app = FastAPI()
app.add_middleware(
    RateLimitMiddleware,
    requests=2,
    window_seconds=60,
    exclude_paths=["/status", "/openapi.json"],
)


@app.get("/items")
def read_items():
    return {"items": []}


@app.get("/status")
def read_status():
    return {"status": "ok"}


client = TestClient(app)

handler_app = FastAPI()


@handler_app.get("/raise-limit")
def raise_limit():
    raise RateLimitExceeded(retry_after=12, limit=5, remaining=0, reset=1_700_000_000)


handler_client = TestClient(handler_app)

plain_app = FastAPI()


@plain_app.get("/items")
def read_plain_items():
    return {"items": []}


plain_client = TestClient(plain_app)

isolated_app = FastAPI()


@isolated_app.get("/items")
def read_isolated_items():
    return {"items": []}


isolated_app.add_middleware(RateLimitMiddleware, requests=1, window_seconds=60)
isolated_client = TestClient(isolated_app)


def _assert_rate_limit_headers(
    response, *, limit: int, remaining: int, retry_after: bool = False
) -> None:
    assert response.headers["x-ratelimit-limit"] == str(limit)
    assert response.headers["x-ratelimit-remaining"] == str(remaining)
    reset = int(response.headers["x-ratelimit-reset"])
    assert reset >= int(time.time())
    if retry_after:
        assert int(response.headers["retry-after"]) >= 1
    else:
        assert "retry-after" not in response.headers


def test_valid_client_ids_do_not_share_quota():
    first_a = client.get("/items", headers={"X-Client-ID": "client-a"})
    first_b = client.get("/items", headers={"X-Client-ID": "client-b"})
    second_a = client.get("/items", headers={"X-Client-ID": "client-a"})
    third_a = client.get("/items", headers={"X-Client-ID": "client-a"})
    second_b = client.get("/items", headers={"X-Client-ID": "client-b"})

    assert first_a.status_code == 200
    assert first_a.json() == {"items": []}
    _assert_rate_limit_headers(first_a, limit=2, remaining=1)
    assert first_b.status_code == 200
    _assert_rate_limit_headers(first_b, limit=2, remaining=1)
    assert second_a.status_code == 200
    _assert_rate_limit_headers(second_a, limit=2, remaining=0)
    assert third_a.status_code == 429
    assert second_b.status_code == 200
    _assert_rate_limit_headers(second_b, limit=2, remaining=0)


def test_missing_and_invalid_client_id_fall_back_to_host():
    missing = isolated_client.get("/items")
    invalid = isolated_client.get("/items", headers={"X-Client-ID": "not a valid id"})
    too_long = isolated_client.get("/items", headers={"X-Client-ID": "a" * 129})

    assert missing.status_code == 200
    assert missing.json() == {"items": []}
    _assert_rate_limit_headers(missing, limit=1, remaining=0)
    assert invalid.status_code == 429
    assert invalid.json() == {"detail": "Rate limit exceeded"}
    assert too_long.status_code == 429
    assert CLIENT_ID_PATTERN.fullmatch("client.1_ok-id")
    assert CLIENT_ID_PATTERN.fullmatch("not a valid id") is None


def test_custom_limit_returns_429_with_headers_and_body():
    response = client.get("/items", headers={"X-Client-ID": "burst-client"})
    allowed = client.get("/items", headers={"X-Client-ID": "burst-client"})
    limited = client.get("/items", headers={"X-Client-ID": "burst-client"})

    assert response.status_code == 200
    assert allowed.status_code == 200
    assert limited.status_code == 429
    assert limited.json() == {"detail": "Rate limit exceeded"}
    _assert_rate_limit_headers(limited, limit=2, remaining=0, retry_after=True)
    assert int(limited.headers["retry-after"]) <= 60


def test_exclude_paths_are_not_counted_or_annotated():
    for _ in range(5):
        status = client.get("/status", headers={"X-Client-ID": "excluded-client"})
        assert status.status_code == 200
        assert status.json() == {"status": "ok"}
        assert "x-ratelimit-limit" not in status.headers
        assert "x-ratelimit-remaining" not in status.headers
        assert "x-ratelimit-reset" not in status.headers
        assert "retry-after" not in status.headers

    counted = client.get("/items", headers={"X-Client-ID": "excluded-client"})
    assert counted.status_code == 200
    _assert_rate_limit_headers(counted, limit=2, remaining=1)


def test_app_without_middleware_has_no_rate_limit_behavior():
    for _ in range(5):
        response = plain_client.get("/items")
        assert response.status_code == 200
        assert response.json() == {"items": []}
        assert "x-ratelimit-limit" not in response.headers
        assert "x-ratelimit-remaining" not in response.headers
        assert "x-ratelimit-reset" not in response.headers
        assert "retry-after" not in response.headers


def test_rate_limit_exceeded_handler():
    response = handler_client.get("/raise-limit")
    assert response.status_code == 429
    assert response.json() == {"detail": "Rate limit exceeded"}
    assert response.headers["retry-after"] == "12"
    assert response.headers["x-ratelimit-limit"] == "5"
    assert response.headers["x-ratelimit-remaining"] == "0"
    assert response.headers["x-ratelimit-reset"] == "1700000000"


def test_resolve_client_key_uses_header_or_host():
    valid_scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": "/items",
        "raw_path": b"/items",
        "query_string": b"",
        "headers": [(b"x-client-id", b"abc.123")],
        "client": ("1.2.3.4", 123),
        "server": ("test", 80),
    }
    invalid_scope = {
        **valid_scope,
        "headers": [(b"x-client-id", b"bad id")],
    }
    missing_scope = {
        **valid_scope,
        "headers": [],
    }
    assert resolve_client_key(Request(valid_scope)) == "id:abc.123"
    assert resolve_client_key(Request(invalid_scope)) == "host:1.2.3.4"
    assert resolve_client_key(Request(missing_scope)) == "host:1.2.3.4"


def test_default_limit_constants():
    middleware = RateLimitMiddleware(app)
    assert middleware.requests == 60
    assert middleware.window_seconds == 60
    assert middleware.exclude_paths == frozenset()
