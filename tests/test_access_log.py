import json
import re
import uuid

from fastapi.access_log import (
    REQUEST_ID_PATTERN,
    build_access_log_record,
    resolve_request_id,
    serialize_access_log,
)

UUID4_PATTERN = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$",
    re.IGNORECASE,
)


def test_build_access_log_record_has_required_fields():
    record = build_access_log_record(
        method="GET",
        path="/items/",
        status_code=200,
        duration_ms=1.25,
        request_id="req-1",
    )
    assert record["method"] == "GET"
    assert record["path"] == "/items/"
    assert record["status_code"] == 200
    assert record["duration_ms"] == 1.25
    assert record["request_id"] == "req-1"
    assert json.loads(serialize_access_log(record))["method"] == "GET"


def test_resolve_request_id_reuses_valid_header():
    assert resolve_request_id("client-req.123_abc") == "client-req.123_abc"
    assert REQUEST_ID_PATTERN.fullmatch("a")
    assert REQUEST_ID_PATTERN.fullmatch("A" * 128)


def test_resolve_request_id_generates_uuid4_when_missing_or_invalid():
    generated = resolve_request_id(None)
    empty = resolve_request_id("")
    too_long = resolve_request_id("a" * 129)
    illegal = resolve_request_id("not a valid id")
    for value in (generated, empty, too_long, illegal):
        assert UUID4_PATTERN.fullmatch(value)
        uuid.UUID(value, version=4)
    assert empty != ""
    assert too_long != "a" * 129
    assert illegal != "not a valid id"
