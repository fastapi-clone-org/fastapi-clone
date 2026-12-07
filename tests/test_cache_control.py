from fastapi.cache_control import (
    format_no_store,
    format_public_cache_control,
    is_mutating_method,
    should_set_default_cache_control,
)


def test_format_helpers():
    assert format_public_cache_control() == "public, max-age=60"
    assert format_public_cache_control(300) == "public, max-age=300"
    assert format_no_store() == "no-store"


def test_mutating_methods():
    assert is_mutating_method("POST")
    assert is_mutating_method("put")
    assert is_mutating_method("GET") is False
    assert should_set_default_cache_control("GET", None, 200) is False
