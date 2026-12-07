import time
from collections.abc import Callable, Sequence

from fastapi.access_log import (
    build_access_log_record,
    resolve_request_id,
    serialize_access_log,
)
from fastapi.logger import logger
from starlette.datastructures import Headers
from starlette.types import ASGIApp, Message, Receive, Scope, Send

AccessLogSink = Callable[[dict[str, object]], None]


class AccessLogMiddleware:
    def __init__(
        self,
        app: ASGIApp,
        *,
        exclude_paths: Sequence[str] | None = None,
        sink: AccessLogSink | None = None,
    ) -> None:
        self.app = app
        self.exclude_paths = frozenset(exclude_paths or ())
        self.sink = sink

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = Headers(scope=scope)
        request_id = resolve_request_id(headers.get("x-request-id"))
        header_map = dict(headers)
        path = scope.get("path", "/")
        query_string = scope.get("query_string", b"").decode("latin-1")
        method = scope["method"]
        start = time.perf_counter()
        status_code = 500

        async def send_with_access_log(message: Message) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = message["status"]
            await send(message)
            if message["type"] == "http.response.body" and not message.get("more_body"):
                duration_ms = (time.perf_counter() - start) * 1000
                record = build_access_log_record(
                    method=method,
                    path=path,
                    query_string=query_string,
                    status_code=status_code,
                    duration_ms=duration_ms,
                    request_id=request_id,
                    headers=header_map,
                )
                logger.info(serialize_access_log(record))

        await self.app(scope, receive, send_with_access_log)
