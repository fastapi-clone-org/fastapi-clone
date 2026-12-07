import json
from collections.abc import Awaitable, Callable, Sequence

from starlette.datastructures import Headers
from starlette.types import Message, Receive, Send

DEFAULT_MAX_BODY_BYTES = 1_048_576
TOO_LARGE_STATUS = 413
TOO_LARGE_DETAIL = "Request body too large"
TOO_LARGE_CONTENT_TYPE = "application/json"
SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})

ReceiveFn = Callable[[], Awaitable[Message]]


def resolve_max_body_bytes(max_body_bytes: int | None) -> int:
    if max_body_bytes is None or max_body_bytes < 1:
        return DEFAULT_MAX_BODY_BYTES
    return max_body_bytes


def is_safe_method(method: str) -> bool:
    return method.upper() in SAFE_METHODS


def should_skip_path(path: str, exclude_paths: Sequence[str] | None) -> bool:
    if not exclude_paths:
        return False
    return path in set(exclude_paths)


def parse_content_length(headers: Headers) -> int | None:
    raw = headers.get("content-length")
    if raw is None or not raw.strip():
        return None
    try:
        value = int(raw)
    except ValueError:
        return None
    if value < 0:
        return None
    return value


def content_length_exceeds_limit(
    headers: Headers, max_body_bytes: int
) -> bool:
    length = parse_content_length(headers)
    if length is None:
        return False
    return length > max_body_bytes


def too_large_body_bytes() -> bytes:
    return json.dumps({"detail": TOO_LARGE_DETAIL}).encode("utf-8")


def too_large_headers(body: bytes) -> list[tuple[bytes, bytes]]:
    return [
        (b"content-type", TOO_LARGE_CONTENT_TYPE.encode("latin-1")),
        (b"content-length", str(len(body)).encode("latin-1")),
    ]


async def send_too_large(send: Send) -> None:
    body = too_large_body_bytes()
    await send(
        {
            "type": "http.response.start",
            "status": TOO_LARGE_STATUS,
            "headers": too_large_headers(body),
        }
    )
    await send({"type": "http.response.body", "body": body})


async def drain_remaining_body(receive: Receive, message: Message) -> None:
    while message.get("more_body"):
        message = await receive()
        if message["type"] != "http.request":
            return


async def read_limited_body(receive: Receive, max_body_bytes: int) -> bytes | None:
    chunks: list[bytes] = []
    total = 0
    more_body = True
    while more_body:
        message = await receive()
        if message["type"] == "http.disconnect":
            break
        if message["type"] != "http.request":
            continue
        chunk = message.get("body", b"")
        total += len(chunk)
        if total > max_body_bytes:
            await drain_remaining_body(receive, message)
            return None
        if chunk:
            chunks.append(chunk)
        more_body = bool(message.get("more_body", False))
    return b"".join(chunks)


def replay_body(body: bytes) -> Receive:
    sent = False

    async def receive() -> Message:
        nonlocal sent
        if not sent:
            sent = True
            return {"type": "http.request", "body": body, "more_body": False}
        return {"type": "http.request", "body": b"", "more_body": False}

    return receive
