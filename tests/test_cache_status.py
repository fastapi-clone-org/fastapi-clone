from fastapi.cache_status import (
    CACHE_STATUS_HIT,
    CACHE_STATUS_MISS,
    is_valid_cache_status,
    resolve_cache_status,
)


def test_resolve_cache_status_defaults_to_miss():
    assert resolve_cache_status() == CACHE_STATUS_MISS
    assert resolve_cache_status(None) == CACHE_STATUS_MISS
    assert resolve_cache_status("nope") == CACHE_STATUS_MISS


def test_resolve_cache_status_accepts_known_values():
    assert resolve_cache_status("hit") == CACHE_STATUS_HIT
    assert is_valid_cache_status("BYPASS")
    assert is_valid_cache_status(None) is False
