import json

from fastapi.problems import (
    DEFAULT_PROBLEM_TYPE,
    PROBLEM_JSON_MEDIA_TYPE,
    json_payload_to_problem,
)
from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send


class ProblemDetailsMiddleware:
    def __init__(
        self,
        app: ASGIApp,
        *,
        type_uri: str = DEFAULT_PROBLEM_TYPE,
    ) -> None:
        self.app = app
        self.type_uri = type_uri

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        start_message: Message | None = None
        body_parts: list[bytes] = []
        passthrough = False
        instance = scope.get("path", "/")

        async def send_problem_details(message: Message) -> None:
            nonlocal start_message, passthrough
            if message["type"] == "http.response.start":
                if message["status"] < 400:
                    passthrough = True
                    await send(message)
                    return
                start_message = message
                return
            if message["type"] != "http.response.body":
                await send(message)
                return
            if passthrough or start_message is None:
                await send(message)
                return
            body_parts.append(message.get("body", b""))
            if message.get("more_body"):
                return
            await _send_converted(
                send,
                start_message,
                b"".join(body_parts),
                instance=instance,
                type_uri=self.type_uri,
            )

        await self.app(scope, receive, send_problem_details)


async def _send_converted(
    send: Send,
    start_message: Message,
    body: bytes,
    *,
    instance: str,
    type_uri: str,
) -> None:
    headers = Headers(raw=start_message["headers"])
    content_type = headers.get("content-type", "")
    if "application/json" not in content_type:
        await send(start_message)
        await send({"type": "http.response.body", "body": body, "more_body": False})
        return
    try:
        payload = json.loads(body.decode("utf-8") or "null")
    except (UnicodeDecodeError, json.JSONDecodeError):
        await send(start_message)
        await send({"type": "http.response.body", "body": body, "more_body": False})
        return
    problem = json_payload_to_problem(
        payload,
        status=start_message["status"],
        instance=instance,
        type_uri=type_uri,
    )
    if problem is None:
        await send(start_message)
        await send({"type": "http.response.body", "body": body, "more_body": False})
        return
    response_headers = MutableHeaders(raw=list(start_message["headers"]))
    if "content-length" in response_headers:
        del response_headers["content-length"]
    if "content-type" in response_headers:
        del response_headers["content-type"]
    response = JSONResponse(
        problem,
        status_code=start_message["status"],
        media_type=PROBLEM_JSON_MEDIA_TYPE,
        headers=dict(response_headers),
    )
    await send(
        {
            "type": "http.response.start",
            "status": response.status_code,
            "headers": response.raw_headers,
        }
    )
    await send(
        {"type": "http.response.body", "body": response.body, "more_body": False}
    )
