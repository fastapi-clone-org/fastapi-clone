import re
import secrets

TRACEPARENT_HEADER = "traceparent"
TRACEPARENT_VERSION = "00"
TRACEPARENT_PATTERN = re.compile(
    r"^00-([0-9a-f]{32})-([0-9a-f]{16})-([0-9a-f]{2})$"
)
ALL_ZERO_TRACE_ID = "0" * 32
ALL_ZERO_PARENT_ID = "0" * 16


def is_valid_traceparent(value: str | None) -> bool:
    if value is None:
        return False
    match = TRACEPARENT_PATTERN.fullmatch(value)
    if match is None:
        return False
    trace_id, parent_id, _flags = match.groups()
    if trace_id == ALL_ZERO_TRACE_ID or parent_id == ALL_ZERO_PARENT_ID:
        return False
    return True


def _non_zero_hex(nbytes: int) -> str:
    value = secrets.token_hex(nbytes)
    while set(value) == {"0"}:
        value = secrets.token_hex(nbytes)
    return value


def generate_traceparent(*, sampled: bool = True) -> str:
    trace_id = _non_zero_hex(16)
    parent_id = _non_zero_hex(8)
    flags = "01" if sampled else "00"
    return f"{TRACEPARENT_VERSION}-{trace_id}-{parent_id}-{flags}"


def resolve_traceparent(header_value: str | None) -> str:
    if is_valid_traceparent(header_value):
        assert header_value is not None
        return header_value
    return generate_traceparent()
