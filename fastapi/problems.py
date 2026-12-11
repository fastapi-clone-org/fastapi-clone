import http
from typing import Any

from fastapi.encoders import jsonable_encoder
from starlette.requests import Request
from starlette.responses import JSONResponse

PROBLEM_JSON_MEDIA_TYPE = "application/problem+json"
DEFAULT_PROBLEM_TYPE = "about:blank"


def http_status_title(status_code: int) -> str:
    try:
        return http.HTTPStatus(status_code).phrase
    except ValueError:
        return "Error"


def build_problem(
    *,
    status: int,
    detail: Any,
    instance: str,
    type_uri: str = DEFAULT_PROBLEM_TYPE,
    errors: list[Any] | None = None,
) -> dict[str, Any]:
    if errors is not None:
        problem_detail: Any = "Request validation failed"
    elif isinstance(detail, str):
        problem_detail = detail
    else:
        problem_detail = str(detail)
    body: dict[str, Any] = {
        "type": type_uri,
        "title": http_status_title(status),
        "status": status,
        "detail": problem_detail,
        "instance": instance,
    }
    if errors is not None:
        body["errors"] = jsonable_encoder(errors)
    return body


def json_payload_to_problem(
    payload: Any,
    *,
    status: int,
    instance: str,
    type_uri: str = DEFAULT_PROBLEM_TYPE,
) -> dict[str, Any] | None:
    if not isinstance(payload, dict) or "detail" not in payload:
        return None
    if "type" in payload and "title" in payload and "instance" in payload:
        return None
    detail = payload["detail"]
    if isinstance(detail, list):
        return build_problem(
            status=status,
            detail="Request validation failed",
            instance=instance,
            type_uri=type_uri,
            errors=detail,
        )
    return build_problem(
        status=status,
        detail=detail,
        instance=instance,
        type_uri=type_uri,
    )


def problem_json_response(
    *,
    status: int,
    detail: Any,
    instance: str,
    type_uri: str = DEFAULT_PROBLEM_TYPE,
    errors: list[Any] | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    return JSONResponse(
        build_problem(
            status=status,
            detail=detail,
            instance=instance,
            type_uri=type_uri,
            errors=errors,
        ),
        status_code=status,
        media_type=PROBLEM_JSON_MEDIA_TYPE,
        headers=headers,
    )


def request_instance(request: Request) -> str:
    return request.url.path
