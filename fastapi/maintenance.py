import json
from collections.abc import Sequence

DEFAULT_RETRY_AFTER = 60
DEFAULT_ALLOW_PATHS = ("/health", "/openapi.json", "/docs")
MAINTENANCE_DETAIL = "Service unavailable"
RETRY_AFTER_HEADER = "retry-after"


def resolve_retry_after(retry_after: int | None) -> int:
    if retry_after is None or retry_after < 1:
        return DEFAULT_RETRY_AFTER
    return retry_after


def resolve_allow_paths(allow_paths: Sequence[str] | None) -> list[str]:
    if allow_paths is None:
        return list(DEFAULT_ALLOW_PATHS)
    return list(allow_paths)


def is_allowed_path(path: str, allow_paths: Sequence[str]) -> bool:
    return path in set(allow_paths)


def maintenance_payload() -> dict[str, str]:
    return {"detail": MAINTENANCE_DETAIL}


def maintenance_body_bytes() -> bytes:
    return json.dumps(maintenance_payload()).encode("utf-8")
