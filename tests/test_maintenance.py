from fastapi.maintenance import (
    DEFAULT_ALLOW_PATHS,
    DEFAULT_RETRY_AFTER,
    MAINTENANCE_DETAIL,
    is_allowed_path,
    maintenance_payload,
    resolve_allow_paths,
    resolve_retry_after,
)


def test_resolve_retry_after():
    assert resolve_retry_after(None) == DEFAULT_RETRY_AFTER
    assert resolve_retry_after(0) == DEFAULT_RETRY_AFTER
    assert resolve_retry_after(120) == 120


def test_resolve_allow_paths():
    assert resolve_allow_paths(None) == list(DEFAULT_ALLOW_PATHS)
    assert resolve_allow_paths([]) == []
    assert resolve_allow_paths(["/ready"]) == ["/ready"]


def test_is_allowed_path():
    assert is_allowed_path("/health", DEFAULT_ALLOW_PATHS)
    assert is_allowed_path("/items/", DEFAULT_ALLOW_PATHS) is False


def test_maintenance_payload():
    assert maintenance_payload() == {"detail": MAINTENANCE_DETAIL}
