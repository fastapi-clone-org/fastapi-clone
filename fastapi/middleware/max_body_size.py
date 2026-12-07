from collections.abc import Sequence

from fastapi.max_body_size import (
    content_length_exceeds_limit,
    is_safe_method,
    read_limited_body,
    replay_body,
    resolve_max_body_bytes,
    send_too_large,
    should_skip_path,
)
from starlette.datastructures import Headers
from starlette.types import ASGIApp, Receive, Scope, Send


class MaxBodySizeMiddleware:
    def __init__(
        self,
        app: ASGIApp,
        max_body_bytes: int = 1_048_576,
        exclude_paths: Sequence[str] | None = None,
    ) -> None:
        self.app = app
        self.max_body_bytes = resolve_max_body_bytes(max_body_bytes)
        self.exclude_paths = list(exclude_paths or [])

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        method = scope.get("method", "GET")
        path = scope.get("path", "")
        if is_safe_method(method) or should_skip_path(path, self.exclude_paths):
            await self.app(scope, receive, send)
            return

        headers = Headers(scope=scope)
        if content_length_exceeds_limit(headers, self.max_body_bytes):
            await send_too_large(send)
            return

        body = await read_limited_body(receive, self.max_body_bytes)
        if body is None:
            await send_too_large(send)
            return

        await self.app(scope, replay_body(body), send)
