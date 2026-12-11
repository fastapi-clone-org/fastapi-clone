import re

SERVER_TIMING_HEADER = "server-timing"
DEFAULT_METRIC_NAME = "app"
METRIC_NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9._-]{0,63}$")


def is_valid_metric_name(name: str) -> bool:
    return bool(METRIC_NAME_PATTERN.fullmatch(name))


def resolve_metric_name(name: str | None) -> str:
    if name is None or not is_valid_metric_name(name):
        return DEFAULT_METRIC_NAME
    return name


def format_server_timing_metric(name: str, dur_ms: float) -> str:
    metric_name = resolve_metric_name(name)
    duration = max(0.0, dur_ms)
    return f"{metric_name};dur={duration:.3f}"


def append_server_timing(existing: str | None, metric: str) -> str:
    if existing is None or not existing.strip():
        return metric
    return f"{existing.strip()}, {metric}"


def parse_dur_ms(header_value: str, metric_name: str) -> float | None:
    for member in header_value.split(","):
        parts = [part.strip() for part in member.split(";") if part.strip()]
        if not parts or parts[0] != metric_name:
            continue
        for param in parts[1:]:
            if param.startswith("dur="):
                try:
                    return float(param[4:])
                except ValueError:
                    return None
    return None
