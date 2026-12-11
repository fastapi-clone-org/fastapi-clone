import time
from collections.abc import Sequence

from fastapi.server_timing import (
    SERVER_TIMING_HEADER,
    append_server_timing,
    format_server_timing_metric,
    resolve_metric_name,
)
from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send


class ServerTimingMiddleware:
    def __init__(
        self,
        app: ASGIApp,
        metric_name: str = "app",
        exclude_paths: Sequence[str] | None = None,
    ) -> None:
        self.app = app
        self.metric_name = resolve_metric_name(metric_name)
        self.exclude_paths = set(exclude_paths or [])

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")
        if path in self.exclude_paths:
            await self.app(scope, receive, send)
            return

        started = time.perf_counter()

        async def send_with_server_timing(message: Message) -> None:
            if message["type"] == "http.response.start":
                dur_ms = (time.perf_counter() - started) * 1000
                metric = format_server_timing_metric(self.metric_name, dur_ms)
                headers = MutableHeaders(raw=message["headers"])
                headers[SERVER_TIMING_HEADER] = append_server_timing(
                    headers.get(SERVER_TIMING_HEADER), metric
                )
            await send(message)

        await self.app(scope, receive, send_with_server_timing)
