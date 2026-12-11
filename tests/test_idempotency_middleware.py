from fastapi import FastAPI
from fastapi.middleware.idempotency import IdempotencyMiddleware
from fastapi.testclient import TestClient

app = FastAPI()
app.add_middleware(IdempotencyMiddleware)

_create_calls = {"count": 0}


@app.post("/items")
def create_item(payload: dict):
    _create_calls["count"] += 1
    return {"name": payload["name"], "calls": _create_calls["count"]}


@app.put("/items/{item_id}")
def replace_item(item_id: str, payload: dict):
    return {"item_id": item_id, "name": payload["name"]}


@app.patch("/items/{item_id}")
def update_item(item_id: str, payload: dict):
    return {"item_id": item_id, "name": payload["name"]}


@app.get("/items")
def list_items():
    return {"items": []}


client = TestClient(app)


def test_missing_key_is_handled_normally():
    response = client.post("/items", json={"name": "alpha"})
    assert response.status_code == 200, response.text
    assert response.json()["name"] == "alpha"
    assert "idempotency-replayed" not in response.headers


def test_invalid_key_returns_400():
    response = client.post(
        "/items",
        json={"name": "bad"},
        headers={"Idempotency-Key": "not a valid key"},
    )
    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid Idempotency-Key"}


def test_empty_key_returns_400():
    response = client.post(
        "/items", json={"name": "empty"}, headers={"Idempotency-Key": ""}
    )
    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid Idempotency-Key"}


def test_first_success_is_stored_and_marked_not_replayed():
    response = client.post(
        "/items",
        json={"name": "stored"},
        headers={"Idempotency-Key": "create-stored-1"},
    )
    assert response.status_code == 200, response.text
    assert response.json()["name"] == "stored"
    assert response.headers["idempotency-replayed"] == "false"


def test_replay_returns_stored_status_and_body():
    first = client.post(
        "/items",
        json={"name": "replay-me"},
        headers={"Idempotency-Key": "create-replay-1"},
    )
    second = client.post(
        "/items",
        json={"name": "replay-me"},
        headers={"Idempotency-Key": "create-replay-1"},
    )
    assert first.status_code == 200
    assert second.status_code == first.status_code
    assert second.json() == first.json()
    assert second.headers["idempotency-replayed"] == "true"
    assert first.headers["idempotency-replayed"] == "false"


def test_same_key_different_body_returns_409():
    first = client.post(
        "/items",
        json={"name": "one"},
        headers={"Idempotency-Key": "create-conflict-1"},
    )
    conflict = client.post(
        "/items",
        json={"name": "two"},
        headers={"Idempotency-Key": "create-conflict-1"},
    )
    assert first.status_code == 200
    assert conflict.status_code == 409
    assert conflict.json() == {"detail": "Idempotency-Key conflict"}


def test_same_key_different_path_returns_409():
    first = client.put(
        "/items/a",
        json={"name": "a"},
        headers={"Idempotency-Key": "path-conflict-1"},
    )
    conflict = client.put(
        "/items/b",
        json={"name": "a"},
        headers={"Idempotency-Key": "path-conflict-1"},
    )
    assert first.status_code == 200
    assert conflict.status_code == 409
    assert conflict.json() == {"detail": "Idempotency-Key conflict"}


def test_put_and_patch_honor_idempotency_key():
    put_first = client.put(
        "/items/1",
        json={"name": "put"},
        headers={"Idempotency-Key": "put-key-1"},
    )
    put_replay = client.put(
        "/items/1",
        json={"name": "put"},
        headers={"Idempotency-Key": "put-key-1"},
    )
    patch_first = client.patch(
        "/items/1",
        json={"name": "patch"},
        headers={"Idempotency-Key": "patch-key-1"},
    )
    patch_replay = client.patch(
        "/items/1",
        json={"name": "patch"},
        headers={"Idempotency-Key": "patch-key-1"},
    )
    assert put_first.headers["idempotency-replayed"] == "false"
    assert put_replay.headers["idempotency-replayed"] == "true"
    assert put_replay.json() == put_first.json()
    assert patch_first.headers["idempotency-replayed"] == "false"
    assert patch_replay.headers["idempotency-replayed"] == "true"
    assert patch_replay.json() == patch_first.json()


def test_get_does_not_use_idempotency_key():
    response = client.get("/items", headers={"Idempotency-Key": "get-key-1"})
    assert response.status_code == 200
    assert "idempotency-replayed" not in response.headers


def test_valid_key_length_boundaries():
    short = client.post(
        "/items", json={"name": "short"}, headers={"Idempotency-Key": "a"}
    )
    long_key = "A" * 256
    long_response = client.post(
        "/items", json={"name": "long"}, headers={"Idempotency-Key": long_key}
    )
    too_long = client.post(
        "/items", json={"name": "too-long"}, headers={"Idempotency-Key": "A" * 257}
    )
    assert short.status_code == 200
    assert long_response.status_code == 200
    assert too_long.status_code == 400
    assert too_long.json() == {"detail": "Invalid Idempotency-Key"}
