import re

from fastapi.trace_context import (
    generate_traceparent,
    is_valid_traceparent,
    resolve_traceparent,
)

TRACEPARENT_PATTERN = re.compile(
    r"^00-[0-9a-f]{32}-[0-9a-f]{16}-[0-9a-f]{2}$"
)
VALID = "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01"


def test_is_valid_traceparent_accepts_w3c_example():
    assert is_valid_traceparent(VALID)


def test_is_valid_traceparent_rejects_invalid_values():
    assert is_valid_traceparent(None) is False
    assert is_valid_traceparent("") is False
    assert is_valid_traceparent("not-a-traceparent") is False
    assert is_valid_traceparent("00-" + ("0" * 32) + "-b7ad6b7169203331-01") is False
    assert is_valid_traceparent("00-0af7651916cd43dd8448eb211c80319c-" + ("0" * 16) + "-01") is False
    assert is_valid_traceparent("01-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01") is False


def test_generate_traceparent_is_valid():
    value = generate_traceparent()
    assert TRACEPARENT_PATTERN.fullmatch(value)
    assert is_valid_traceparent(value)
    other = generate_traceparent()
    assert value != other


def test_resolve_traceparent_reuses_valid_header():
    assert resolve_traceparent(VALID) == VALID


def test_resolve_traceparent_generates_when_missing_or_invalid():
    generated = resolve_traceparent(None)
    invalid = resolve_traceparent("bad")
    assert is_valid_traceparent(generated)
    assert is_valid_traceparent(invalid)
    assert generated != "bad"
    assert invalid != "bad"
