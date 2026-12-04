from fastapi import FastAPI, HTTPException
from fastapi.exception_handlers import (
    problem_http_exception_handler,
    problem_validation_exception_handler,
)
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.problem_details import ProblemDetailsMiddleware
from fastapi.testclient import TestClient
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException

app = FastAPI()
app.add_middleware(ProblemDetailsMiddleware)


class Item(BaseModel):
    name: str
    price: float


@app.get("/items/{item_id}")
def read_item(item_id: str):
    if item_id == "missing":
        raise HTTPException(status_code=404, detail="Item not found")
    return {"item_id": item_id}


@app.get("/items-header/{item_id}")
def read_item_header(item_id: str):
    raise HTTPException(
        status_code=404,
        detail="Item not found",
        headers={"X-Error": "There goes my error"},
    )


@app.post("/items/")
def create_item(item: Item):
    return item


client = TestClient(app)

plain_app = FastAPI()


@plain_app.get("/items/{item_id}")
def read_plain_item(item_id: str):
    raise HTTPException(status_code=404, detail="Item not found")


plain_client = TestClient(plain_app)

handler_app = FastAPI()
handler_app.add_exception_handler(StarletteHTTPException, problem_http_exception_handler)
handler_app.add_exception_handler(
    RequestValidationError, problem_validation_exception_handler
)


@handler_app.get("/gone")
def gone():
    raise HTTPException(status_code=404, detail="Gone fishing")


handler_client = TestClient(handler_app)


def test_httpexception_uses_problem_json():
    response = client.get("/items/missing")
    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.json() == {
        "type": "about:blank",
        "title": "Not Found",
        "status": 404,
        "detail": "Item not found",
        "instance": "/items/missing",
    }


def test_successful_response_is_unchanged():
    response = client.get("/items/foo")
    assert response.status_code == 200
    assert response.json() == {"item_id": "foo"}
    assert response.headers["content-type"].startswith("application/json")
    assert "type" not in response.json()


def test_validation_error_includes_errors_extension():
    response = client.post("/items/", json={"name": "no-price"})
    assert response.status_code == 422
    assert response.headers["content-type"].startswith("application/problem+json")
    body = response.json()
    assert body["type"] == "about:blank"
    assert body["title"] == "Unprocessable Entity"
    assert body["status"] == 422
    assert body["detail"] == "Request validation failed"
    assert body["instance"] == "/items/"
    assert isinstance(body["errors"], list)
    assert body["errors"]


def test_instance_is_the_request_path():
    response = client.get("/items/missing")
    assert response.json()["instance"] == "/items/missing"


def test_custom_exception_headers_are_preserved():
    response = client.get("/items-header/x")
    assert response.status_code == 404
    assert response.headers["x-error"] == "There goes my error"
    assert response.headers["content-type"].startswith("application/problem+json")


def test_app_without_middleware_keeps_detail_json():
    response = plain_client.get("/items/missing")
    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/json")
    assert response.json() == {"detail": "Item not found"}


def test_problem_exception_handlers():
    response = handler_client.get("/gone")
    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.json()["detail"] == "Gone fishing"
    assert response.json()["instance"] == "/gone"
