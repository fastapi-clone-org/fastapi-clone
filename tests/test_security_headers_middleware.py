from fastapi import FastAPI
from fastapi.middleware.security_headers import SecurityHeadersMiddleware
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

EXPECTED_SECURITY_HEADERS = {
    "x-content-type-options": "nosniff",
    "x-frame-options": "DENY",
    "referrer-policy": "strict-origin-when-cross-origin",
    "x-xss-protection": "0",
    "content-security-policy": "default-src 'self'",
}

app = FastAPI()
app.add_middleware(SecurityHeadersMiddleware)


@app.get("/items")
def read_items():
    return {"items": []}


@app.get("/framed")
def framed():
    return JSONResponse({"ok": True}, headers={"X-Frame-Options": "SAMEORIGIN"})


client = TestClient(app)

plain_app = FastAPI()


@plain_app.get("/items")
def read_plain_items():
    return {"items": []}


plain_client = TestClient(plain_app)


def _assert_default_security_headers(response, *, overrides: dict[str, str] | None = None):
    expected = {**EXPECTED_SECURITY_HEADERS, **(overrides or {})}
    for name, value in expected.items():
        assert response.headers[name] == value


def test_get_includes_default_security_headers():
    response = client.get("/items")
    assert response.status_code == 200, response.text
    _assert_default_security_headers(response)


def test_404_includes_default_security_headers():
    response = client.get("/missing")
    assert response.status_code == 404
    _assert_default_security_headers(response)


def test_does_not_overwrite_route_set_header():
    response = client.get("/framed")
    assert response.status_code == 200, response.text
    _assert_default_security_headers(response, overrides={"x-frame-options": "SAMEORIGIN"})


def test_app_without_middleware_does_not_set_security_headers():
    response = plain_client.get("/items")
    assert response.status_code == 200, response.text
    for name in EXPECTED_SECURITY_HEADERS:
        assert name not in response.headers
