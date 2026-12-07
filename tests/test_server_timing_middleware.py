from fastapi import FastAPI
from fastapi.middleware.server_timing import ServerTimingMiddleware
from fastapi.responses import JSONResponse
from fastapi.server_timing import parse_dur_ms
from fastapi.testclient import TestClient

app = FastAPI()
app.add_middleware(ServerTimingMiddleware)


@app.get("/items/")
def read_items():
    return [{"name": "Plumbus"}]


client = TestClient(app)


def test_get_sets_default_app_metric():
    response = client.get("/items/")
    assert response.status_code == 200, response.text
    header = response.headers["server-timing"]
    dur = parse_dur_ms(header, "app")
    assert dur is not None
    assert dur >= 0
    assert header.startswith("app;dur=")


def test_404_includes_server_timing():
    response = client.get("/missing")
    assert response.status_code == 404
    assert parse_dur_ms(response.headers["server-timing"], "app") is not None


def test_custom_metric_name():
    named = FastAPI()
    named.add_middleware(ServerTimingMiddleware, metric_name="fastapi")

    @named.get("/items/")
    def read_named():
        return {"ok": True}

    response = TestClient(named).get("/items/")
    assert response.status_code == 200, response.text
    header = response.headers["server-timing"]
    assert parse_dur_ms(header, "fastapi") is not None
    assert parse_dur_ms(header, "app") is None


def test_exclude_paths_skip_header():
    excluded = FastAPI()
    excluded.add_middleware(
        ServerTimingMiddleware, exclude_paths=["/health", "/openapi.json"]
    )

    @excluded.get("/items/")
    def read_included():
        return {"ok": True}

    @excluded.get("/health")
    def read_health():
        return {"status": "ok"}

    http = TestClient(excluded)
    counted = http.get("/items/")
    skipped = http.get("/health")
    assert "server-timing" in counted.headers
    assert "server-timing" not in skipped.headers


def test_appends_existing_server_timing():
    combined = FastAPI()
    combined.add_middleware(ServerTimingMiddleware)

    @combined.get("/query/")
    def read_query():
        return JSONResponse(
            {"ok": True}, headers={"Server-Timing": "db;dur=12.500"}
        )

    response = TestClient(combined).get("/query/")
    assert response.status_code == 200, response.text
    header = response.headers["server-timing"]
    assert parse_dur_ms(header, "db") == 12.5
    assert parse_dur_ms(header, "app") is not None
    assert header.startswith("db;dur=12.500, app;dur=")
