import hashlib

from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

SAFE_METHODS = {"GET", "HEAD"}
MUTATING_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


def make_etag(body: bytes) -> str:
    return f'"{hashlib.sha256(body).hexdigest()}"'


def if_none_match_matches(header_value: str | None, etag: str) -> bool:
    if header_value is None:
        return False
    for raw_tag in header_value.split(","):
        tag = raw_tag.strip()
        if tag.startswith(("W/", "w/")):
            continue
        if tag == "*" or tag == etag:
            return True
    return False


class ETagMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        method = scope["method"]
        if method in MUTATING_METHODS:
            await self.app(scope, receive, send)
            return

        if_none_match = Headers(scope=scope).get("if-none-match")
        start_message: Message | None = None
        body_parts: list[bytes] = []

        async def send_with_etag(message: Message) -> None:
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
            await _finalize_response(
                send,
                start_message,
                body,
                method=method,
                if_none_match=if_none_match,
            )

        await self.app(scope, receive, send_with_etag)


async def _finalize_response(
    send: Send,
    start_message: Message,
    body: bytes,
    *,
    method: str,
    if_none_match: str | None,
) -> None:
    headers = MutableHeaders(raw=start_message["headers"])
    status = start_message["status"]
    existing_etag = headers.get("etag")
    is_success = method in SAFE_METHODS and 200 <= status < 300

    etag = existing_etag
    if is_success and etag is None:
        etag = make_etag(body)
        headers["etag"] = etag

    if is_success and etag is not None and if_none_match_matches(if_none_match, etag):
        headers["content-length"] = "0"
        start_message = {
            **start_message,
            "status": 304,
            "headers": headers.raw,
        }
        body = b""
    else:
        start_message = {**start_message, "headers": headers.raw}

    await send(start_message)
    await send({"type": "http.response.body", "body": body, "more_body": False})
