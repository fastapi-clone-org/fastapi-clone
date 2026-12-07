import json
from collections.abc import Sequence

from fastapi.maintenance import resolve_allow_paths, resolve_retry_after
from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send


class MaintenanceMiddleware:
    def __init__(
        self,
        app: ASGIApp,
        enabled: bool = False,
        retry_after: int = 60,
        allow_paths: Sequence[str] | None = None,
    ) -> None:
        self.app = app
        self.enabled = enabled
        self.retry_after = resolve_retry_after(retry_after)
        self.allow_paths = resolve_allow_paths(allow_paths)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or not self.enabled:
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")
        if path == "/health":
            await self.app(scope, receive, send)
            return

        body = json.dumps({"message": "Service unavailable"}).encode("utf-8")

        async def send_maintenance(message: Message) -> None:
            if message["type"] == "http.response.start":
                message = dict(message)
                message["status"] = 503
                headers = MutableHeaders(raw=message["headers"])
                headers["content-type"] = "application/json"
                headers["content-length"] = str(len(body))
                headers["retry-after"] = "60"
                message["headers"] = headers.raw
            elif message["type"] == "http.response.body":
                message = dict(message)
                message["body"] = body
                message["more_body"] = False
            await send(message)

        await self.app(scope, receive, send_maintenance)
