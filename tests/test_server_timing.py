from fastapi.server_timing import (
    append_server_timing,
    format_server_timing_metric,
    parse_dur_ms,
    resolve_metric_name,
)


def test_format_server_timing_metric():
    assert format_server_timing_metric("app", 1.25) == "app;dur=1.250"
    assert format_server_timing_metric("app", -1) == "app;dur=0.000"


def test_resolve_metric_name():
    assert resolve_metric_name("fastapi") == "fastapi"
    assert resolve_metric_name(None) == "app"
    assert resolve_metric_name("1bad") == "app"
    assert resolve_metric_name("has space") == "app"


def test_append_server_timing():
    assert append_server_timing(None, "app;dur=1.000") == "app;dur=1.000"
    assert (
        append_server_timing("db;dur=12.500", "app;dur=1.250")
        == "db;dur=12.500, app;dur=1.250"
    )


def test_parse_dur_ms():
    header = "db;dur=12.500, app;dur=1.250"
    assert parse_dur_ms(header, "db") == 12.5
    assert parse_dur_ms(header, "app") == 1.25
    assert parse_dur_ms(header, "missing") is None
