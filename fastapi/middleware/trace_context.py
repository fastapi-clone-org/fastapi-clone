from fastapi.trace_context import TRACEPARENT_HEADER, resolve_traceparent
from fastapi.trace_ids import parse_span_id, parse_trace_id
from fastapi.tracestate import TRACESTATE_HEADER, resolve_tracestate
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
        tracestate = resolve_tracestate(headers.get(TRACESTATE_HEADER))
        state = scope.setdefault("state", {})
        state["traceparent"] = traceparent
        state["trace_id"] = parse_trace_id(traceparent)
        state["span_id"] = parse_span_id(traceparent)
        state["tracestate"] = tracestate

        async def send_with_trace_context(message: Message) -> None:
            if message["type"] == "http.response.start":
                response_headers = MutableHeaders(raw=message["headers"])
                response_headers[TRACEPARENT_HEADER] = traceparent
                if tracestate is not None:
                    response_headers[TRACESTATE_HEADER] = tracestate
            await send(message)

        await self.app(scope, receive, send_with_trace_context)
