from fastapi.cache_control import CACHE_CONTROL_HEADER
from fastapi.cache_status import CACHE_STATUS_HEADER, resolve_cache_status
from fastapi.http_date import HTTP_DATE_HEADER, format_http_date
from fastapi.vary import VARY_HEADER, with_accept
from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send


class CacheControlMiddleware:
    def __init__(self, app: ASGIApp, max_age: int = 60) -> None:
        self.app = app
        self.max_age = max_age

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_with_cache_headers(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(raw=message["headers"])
                if HTTP_DATE_HEADER not in headers:
                    headers[HTTP_DATE_HEADER] = format_http_date()
                headers[VARY_HEADER] = with_accept(headers.get(VARY_HEADER))
                headers[CACHE_STATUS_HEADER] = resolve_cache_status()
                if CACHE_CONTROL_HEADER in headers:
                    del headers[CACHE_CONTROL_HEADER]
            await send(message)

        await self.app(scope, receive, send_with_cache_headers)
