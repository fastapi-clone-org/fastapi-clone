import hashlib
import re
import threading
from dataclasses import dataclass

from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

IDEMPOTENCY_KEY_HEADER = "Idempotency-Key"
IDEMPOTENCY_REPLAYED_HEADER = "Idempotency-Replayed"
IDEMPOTENCY_KEY_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,256}$")
MUTATING_METHODS = {"POST", "PUT", "PATCH"}


def is_valid_idempotency_key(value: str) -> bool:
    return bool(IDEMPOTENCY_KEY_PATTERN.fullmatch(value))


def request_fingerprint(method: str, path: str, body: bytes) -> str:
    digest = hashlib.sha256()
    digest.update(method.encode("utf-8"))
    digest.update(b"\0")
    digest.update(path.encode("utf-8"))
    digest.update(b"\0")
    digest.update(body)
    return digest.hexdigest()


@dataclass
class StoredResponse:
    fingerprint: str
    status: int
    headers: list[tuple[bytes, bytes]]
    body: bytes


class InMemoryIdempotencyStore:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._items: dict[str, StoredResponse] = {}

    def get(self, key: str) -> StoredResponse | None:
        with self._lock:
            return self._items.get(key)

    def put(self, key: str, stored: StoredResponse) -> None:
        with self._lock:
            self._items.setdefault(key, stored)


async def _read_body(receive: Receive) -> tuple[bytes, list[Message]]:
    messages: list[Message] = []
    body_parts: list[bytes] = []
    more_body = True
    while more_body:
        message = await receive()
        messages.append(message)
        if message["type"] != "http.request":
            break
        body_parts.append(message.get("body", b""))
        more_body = bool(message.get("more_body"))
    return b"".join(body_parts), messages


def _replay_receive(messages: list[Message], receive: Receive) -> Receive:
    queued = list(messages)

    async def inner() -> Message:
        if queued:
            return queued.pop(0)
        return await receive()

    return inner


class IdempotencyMiddleware:
    def __init__(
        self, app: ASGIApp, *, store: InMemoryIdempotencyStore | None = None
    ) -> None:
        self.app = app
        self.store = store or InMemoryIdempotencyStore()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["method"] not in MUTATING_METHODS:
            await self.app(scope, receive, send)
            return

        raw_key = Headers(scope=scope).get("idempotency-key")
        if raw_key is None:
            await self.app(scope, receive, send)
            return
        if not is_valid_idempotency_key(raw_key):
            response = JSONResponse(
                {"detail": "Invalid Idempotency-Key"}, status_code=400
            )
            await response(scope, receive, send)
            return

        body, messages = await _read_body(receive)
        fingerprint = request_fingerprint(scope["method"], scope.get("path", ""), body)
        stored = self.store.get(raw_key)
        if stored is not None and stored.fingerprint != fingerprint:
            response = JSONResponse(
                {"detail": "Idempotency-Key conflict"}, status_code=409
            )
            await response(scope, receive, send)
            return
        if stored is not None:
            await _send_stored(send, stored, replayed=True)
            return

        await self.app(
            scope,
            _replay_receive(messages, receive),
            _capture_send(send, self.store, raw_key, fingerprint),
        )


def _capture_send(
    send: Send,
    store: InMemoryIdempotencyStore,
    key: str,
    fingerprint: str,
) -> Send:
    start_message: Message | None = None
    body_parts: list[bytes] = []

    async def send_with_store(message: Message) -> None:
        nonlocal start_message
        if message["type"] == "http.response.start":
            start_message = message
            return
        if message["type"] != "http.response.body" or start_message is None:
            await send(message)
            return
        body_parts.append(message.get("body", b""))
        if message.get("more_body"):
            return
        body = b"".join(body_parts)
        headers = MutableHeaders(raw=list(start_message["headers"]))
        status = start_message["status"]
        if 200 <= status < 300:
            headers[IDEMPOTENCY_REPLAYED_HEADER] = "false"
            store.put(
                key,
                StoredResponse(
                    fingerprint=fingerprint,
                    status=status,
                    headers=list(headers.raw),
                    body=body,
                ),
            )
        start_message = {**start_message, "headers": headers.raw}
        await send(start_message)
        await send({"type": "http.response.body", "body": body, "more_body": False})

    return send_with_store


async def _send_stored(send: Send, stored: StoredResponse, *, replayed: bool) -> None:
    headers = MutableHeaders(raw=list(stored.headers))
    headers[IDEMPOTENCY_REPLAYED_HEADER] = "true" if replayed else "false"
    await send(
        {
            "type": "http.response.start",
            "status": stored.status,
            "headers": headers.raw,
        }
    )
    await send({"type": "http.response.body", "body": stored.body, "more_body": False})
