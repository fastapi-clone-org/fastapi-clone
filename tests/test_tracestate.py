import pytest
from fastapi.tracestate import (
    format_tracestate,
    is_valid_tracestate,
    parse_tracestate_members,
    resolve_tracestate,
    split_tracestate,
)

VALID = "vendorname=opaque-value"


def test_valid_tracestate():
    assert is_valid_tracestate(VALID)
    assert is_valid_tracestate("foo=bar,baz=qux")
    assert resolve_tracestate(f" {VALID} ") == VALID
    assert split_tracestate("foo=bar, baz=qux") == ["foo=bar", "baz=qux"]
    assert parse_tracestate_members("foo=bar,baz=qux") == [
        ("foo", "bar"),
        ("baz", "qux"),
    ]
    assert format_tracestate([("foo", "bar"), ("baz", "qux")]) == "foo=bar,baz=qux"


def test_invalid_tracestate():
    assert is_valid_tracestate(None) is False
    assert is_valid_tracestate("") is False
    assert is_valid_tracestate("NOT VALID") is False
    assert is_valid_tracestate("=missing-key") is False
    assert is_valid_tracestate("a" * 513) is False
    assert is_valid_tracestate(",".join(f"k{i}=v" for i in range(33))) is False
    assert resolve_tracestate("NOT VALID") is None
    assert resolve_tracestate(None) is None
    with pytest.raises(ValueError):
        parse_tracestate_members("NOT VALID")
    with pytest.raises(ValueError):
        format_tracestate([("NOT VALID", "x")])
