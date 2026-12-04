import math
import re
import threading
import time
from collections.abc import Sequence
from dataclasses import dataclass

from fastapi.exceptions import RateLimitExceeded
from starlette.datastructures import MutableHeaders
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

CLIENT_ID_HEADER = "X-Client-ID"
CLIENT_ID_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,128}$")
DEFAULT_REQUESTS = 60
DEFAULT_WINDOW_SECONDS = 60
RATE_LIMIT_LIMIT_HEADER = "X-RateLimit-Limit"
RATE_LIMIT_REMAINING_HEADER = "X-RateLimit-Remaining"
RATE_LIMIT_RESET_HEADER = "X-RateLimit-Reset"


def resolve_client_key(request: Request) -> str:
    client_id = request.headers.get("x-client-id")
    if client_id is not None and CLIENT_ID_PATTERN.fullmatch(client_id):
        return f"id:{client_id}"
    host = request.client.host if request.client is not None else "unknown"
    return f"host:{host}"


def retry_after_seconds(window_start: float, window_seconds: int, now: float) -> int:
    remaining = math.ceil(window_start + window_seconds - now)
    return max(1, remaining)


@dataclass(frozen=True, slots=True)
class RateLimitResult:
    allowed: bool
    limit: int
    remaining: int
    reset: int
    retry_after: int


@dataclass
class _Window:
    start: float
    count: int


class InMemoryRateLimitStore:
    def __init__(self, requests: int, window_seconds: int) -> None:
        self.requests = requests
        self.window_seconds = window_seconds
        self._windows: dict[str, _Window] = {}
        self._lock = threading.Lock()

    def hit(self, key: str, *, now: float | None = None) -> RateLimitResult:
        current_time = time.time() if now is None else now
        with self._lock:
            window = self._windows.get(key)
            if window is None or current_time >= window.start + self.window_seconds:
                window = _Window(start=current_time, count=0)
            reset = int(window.start + self.window_seconds)
            if window.count >= self.requests:
                self._windows[key] = window
                return RateLimitResult(
                    allowed=False,
                    limit=self.requests,
                    remaining=0,
                    reset=reset,
                    retry_after=retry_after_seconds(
                        window.start, self.window_seconds, current_time
                    ),
                )
            window.count += 1
            self._windows[key] = window
            return RateLimitResult(
                allowed=True,
                limit=self.requests,
                remaining=self.requests - window.count,
                reset=reset,
                retry_after=0,
            )


def apply_rate_limit_headers(headers: MutableHeaders, result: RateLimitResult) -> None:
    if RATE_LIMIT_LIMIT_HEADER not in headers:
        headers[RATE_LIMIT_LIMIT_HEADER] = str(result.limit)
    if RATE_LIMIT_REMAINING_HEADER not in headers:
        headers[RATE_LIMIT_REMAINING_HEADER] = str(result.remaining)
    if RATE_LIMIT_RESET_HEADER not in headers:
        headers[RATE_LIMIT_RESET_HEADER] = str(result.reset)
    if not result.allowed and "retry-after" not in headers:
        headers["Retry-After"] = str(result.retry_after)


class RateLimitMiddleware:
    def __init__(
        self,
        app: ASGIApp,
        *,
        requests: int = DEFAULT_REQUESTS,
        window_seconds: int = DEFAULT_WINDOW_SECONDS,
        exclude_paths: Sequence[str] | None = None,
        store: InMemoryRateLimitStore | None = None,
    ) -> None:
        if requests < 1:
            raise ValueError("requests must be >= 1")
        if window_seconds < 1:
            raise ValueError("window_seconds must be >= 1")
        self.app = app
        self.requests = requests
        self.window_seconds = window_seconds
        self.exclude_paths = frozenset(exclude_paths or ())
        self.store = store or InMemoryRateLimitStore(
            requests=requests, window_seconds=window_seconds
        )

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        if scope.get("path") in self.exclude_paths:
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)
        result = self.store.hit(resolve_client_key(request))
        if not result.allowed:
            exc = RateLimitExceeded(
                result.retry_after,
                limit=result.limit,
                remaining=result.remaining,
                reset=result.reset,
            )
            response = JSONResponse(
                {"detail": exc.detail},
                status_code=exc.status_code,
                headers=exc.headers,
            )
            await response(scope, receive, send)
            return

        async def send_with_rate_limit_headers(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(raw=message["headers"])
                apply_rate_limit_headers(headers, result)
            await send(message)

        await self.app(scope, receive, send_with_rate_limit_headers)
