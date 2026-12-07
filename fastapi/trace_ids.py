from dataclasses import dataclass

from fastapi.trace_context import TRACEPARENT_PATTERN, is_valid_traceparent


@dataclass(frozen=True)
class TraceIds:
    trace_id: str
    span_id: str
    flags: str


def _match_traceparent(traceparent: str):
    if not is_valid_traceparent(traceparent):
        raise ValueError("Invalid traceparent")
    match = TRACEPARENT_PATTERN.fullmatch(traceparent)
    assert match is not None
    return match


def parse_trace_id(traceparent: str) -> str:
    return _match_traceparent(traceparent).group(1)


def parse_span_id(traceparent: str) -> str:
    return _match_traceparent(traceparent).group(2)


def parse_trace_flags(traceparent: str) -> str:
    return _match_traceparent(traceparent).group(3)


def parse_trace_ids(traceparent: str) -> TraceIds:
    match = _match_traceparent(traceparent)
    return TraceIds(
        trace_id=match.group(1),
        span_id=match.group(2),
        flags=match.group(3),
    )


def is_sampled(traceparent: str) -> bool:
    flags = parse_trace_flags(traceparent)
    return int(flags, 16) & 0x01 == 0x01
