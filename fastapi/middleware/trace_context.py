from fastapi.trace_context import TRACEPARENT_HEADER, resolve_traceparent
from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send


class TraceContextMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = Headers(scope=scope)
        traceparent = resolve_traceparent(headers.get(TRACEPARENT_HEADER))
        scope.setdefault("state", {})["traceparent"] = traceparent

        async def send_with_traceparent(message: Message) -> None:
            if message["type"] == "http.response.start":
                response_headers = MutableHeaders(raw=message["headers"])
                response_headers[TRACEPARENT_HEADER] = traceparent
            await send(message)

        await self.app(scope, receive, send_with_traceparent)
