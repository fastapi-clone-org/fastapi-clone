from fastapi import FastAPI
from fastapi.middleware.maintenance import MaintenanceMiddleware
from fastapi.testclient import TestClient

enabled_app = FastAPI()
enabled_app.add_middleware(MaintenanceMiddleware, enabled=True)


@enabled_app.get("/items/")
def read_items():
    return [{"name": "Plumbus"}]


@enabled_app.get("/health")
def health():
    return {"status": "ok"}


enabled_client = TestClient(enabled_app)

disabled_app = FastAPI()
disabled_app.add_middleware(MaintenanceMiddleware, enabled=False)


@disabled_app.get("/items/")
def read_items_disabled():
    return [{"name": "Plumbus"}]


disabled_client = TestClient(disabled_app)


def test_enabled_returns_503():
    response = enabled_client.get("/items/")
    assert response.status_code == 503, response.text
    assert "retry-after" in response.headers


def test_disabled_passthrough():
    response = disabled_client.get("/items/")
    assert response.status_code == 200, response.text
    assert response.json() == [{"name": "Plumbus"}]


def test_health_is_available_when_enabled():
    response = enabled_client.get("/health")
    assert response.status_code == 200, response.text
    assert response.json() == {"status": "ok"}
