from datetime import datetime, timezone

from fastapi.http_date import format_http_date, is_valid_http_date, parse_http_date


def test_format_http_date_is_gmt():
    value = format_http_date(datetime(2026, 12, 7, 6, 0, 0, tzinfo=timezone.utc))
    assert value == "Mon, 07 Dec 2026 06:00:00 GMT"
    assert is_valid_http_date(value)


def test_parse_http_date_roundtrip():
    raw = "Mon, 07 Dec 2026 06:00:00 GMT"
    parsed = parse_http_date(raw)
    assert parsed is not None
    assert parsed.tzinfo is not None
    assert format_http_date(parsed) == raw


def test_parse_http_date_rejects_invalid():
    assert parse_http_date(None) is None
    assert parse_http_date("") is None
    assert parse_http_date("not-a-date") is None
    assert is_valid_http_date("nope") is False
