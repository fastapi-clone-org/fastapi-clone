import pytest
from fastapi.trace_context import generate_traceparent
from fastapi.trace_ids import (
    TraceIds,
    is_sampled,
    parse_span_id,
    parse_trace_flags,
    parse_trace_id,
    parse_trace_ids,
)

VALID = "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01"
UNSAMPLED = "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-00"


def test_parse_trace_id_and_span_id():
    assert parse_trace_id(VALID) == "0af7651916cd43dd8448eb211c80319c"
    assert parse_span_id(VALID) == "b7ad6b7169203331"
    assert parse_trace_flags(VALID) == "01"


def test_parse_trace_ids_dataclass():
    parts = parse_trace_ids(VALID)
    assert parts == TraceIds(
        trace_id="0af7651916cd43dd8448eb211c80319c",
        span_id="b7ad6b7169203331",
        flags="01",
    )
    assert is_sampled(VALID) is True
    assert is_sampled(UNSAMPLED) is False


def test_parse_generated_traceparent():
    value = generate_traceparent()
    trace_id = parse_trace_id(value)
    span_id = parse_span_id(value)
    assert len(trace_id) == 32
    assert len(span_id) == 16
    assert trace_id != "0" * 32
    assert span_id != "0" * 16
    assert is_sampled(value) is True
    assert parse_trace_flags(generate_traceparent(sampled=False)) == "00"


def test_parse_rejects_invalid_traceparent():
    with pytest.raises(ValueError):
        parse_trace_id("bad")
    with pytest.raises(ValueError):
        parse_span_id("bad")
    with pytest.raises(ValueError):
        parse_trace_flags("bad")
    with pytest.raises(ValueError):
        parse_trace_ids("00-" + "0" * 32 + "-" + "0" * 16 + "-01")
