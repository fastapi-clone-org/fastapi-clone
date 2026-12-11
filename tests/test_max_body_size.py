import pytest
from fastapi.max_body_size import (
    DEFAULT_MAX_BODY_BYTES,
    TOO_LARGE_DETAIL,
    content_length_exceeds_limit,
    is_safe_method,
    parse_content_length,
    read_limited_body,
    replay_body,
    resolve_max_body_bytes,
    should_skip_path,
    too_large_body_bytes,
)
from starlette.datastructures import Headers


def test_resolve_max_body_bytes():
    assert resolve_max_body_bytes(None) == DEFAULT_MAX_BODY_BYTES
    assert resolve_max_body_bytes(0) == DEFAULT_MAX_BODY_BYTES
    assert resolve_max_body_bytes(-10) == DEFAULT_MAX_BODY_BYTES
    assert resolve_max_body_bytes(16) == 16


def test_parse_content_length():
    assert parse_content_length(Headers({})) is None
    assert parse_content_length(Headers({"content-length": "12"})) == 12
    assert parse_content_length(Headers({"content-length": "nope"})) is None
    assert parse_content_length(Headers({"content-length": "-1"})) is None


def test_content_length_exceeds_limit():
    over = Headers({"content-length": "17"})
    under = Headers({"content-length": "16"})
    missing = Headers({})
    assert content_length_exceeds_limit(over, 16) is True
    assert content_length_exceeds_limit(under, 16) is False
    assert content_length_exceeds_limit(missing, 16) is False


def test_safe_methods_and_exclude_paths():
    assert is_safe_method("GET")
    assert is_safe_method("head")
    assert is_safe_method("OPTIONS")
    assert is_safe_method("POST") is False
    assert should_skip_path("/health", ["/health", "/ingest/"])
    assert should_skip_path("/upload/", ["/health"]) is False
    assert should_skip_path("/upload/", None) is False


def test_too_large_body_is_json_detail():
    body = too_large_body_bytes()
    assert b'"detail"' in body
    assert TOO_LARGE_DETAIL.encode() in body


@pytest.mark.anyio
async def test_read_limited_body_allows_under_limit():
    messages = [
        {"type": "http.request", "body": b"hello", "more_body": True},
        {"type": "http.request", "body": b"!", "more_body": False},
    ]

    async def receive():
        return messages.pop(0)

    body = await read_limited_body(receive, 16)
    assert body == b"hello!"


@pytest.mark.anyio
async def test_read_limited_body_rejects_over_limit():
    messages = [
        {"type": "http.request", "body": b"12345", "more_body": True},
        {"type": "http.request", "body": b"67890", "more_body": False},
    ]

    async def receive():
        return messages.pop(0)

    body = await read_limited_body(receive, 8)
    assert body is None


@pytest.mark.anyio
async def test_replay_body_sends_once():
    receive = replay_body(b"abc")
    first = await receive()
    second = await receive()
    assert first == {"type": "http.request", "body": b"abc", "more_body": False}
    assert second["body"] == b""
