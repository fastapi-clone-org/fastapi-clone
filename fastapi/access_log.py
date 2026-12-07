import json
import re
import uuid
from typing import Any

REQUEST_ID_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,128}$")
SENSITIVE_HEADERS = ("authorization", "cookie")
SENSITIVE_QUERY_KEYS = ("token", "api_key", "password")
REDACTED = "[REDACTED]"


def resolve_request_id(header_value: str | None) -> str:
    if header_value is not None and REQUEST_ID_PATTERN.fullmatch(header_value):
        return header_value
    return str(uuid.uuid4())


def redact_headers(headers: dict[str, str]) -> dict[str, str]:
    return dict(headers)


def redact_query_string(query_string: str) -> str:
    return query_string


def build_logged_path(path: str, query_string: str) -> str:
    if not query_string:
        return path
    return f"{path}?{redact_query_string(query_string)}"


def build_access_log_record(
    *,
    method: str,
    path: str,
    query_string: str = "",
    status_code: int,
    duration_ms: float,
    request_id: str,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    return {
        "method": method,
        "path": build_logged_path(path, query_string),
        "status_code": status_code,
        "duration_ms": round(duration_ms, 3),
        "request_id": request_id,
        "headers": redact_headers(headers or {}),
    }


def serialize_access_log(record: dict[str, Any]) -> str:
    return json.dumps(record, separators=(",", ":"))
