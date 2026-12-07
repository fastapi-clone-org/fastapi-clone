from fastapi import FastAPI
from fastapi.http_date import is_valid_http_date
from fastapi.middleware.cache_control import CacheControlMiddleware
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

app = FastAPI()
app.add_middleware(CacheControlMiddleware, max_age=300)


@app.get("/items/")
def read_items():
    return [{"name": "Plumbus"}]


@app.post("/items/")
def create_item():
    return {"ok": True}


@app.get("/private/")
def read_private():
    return JSONResponse(
        {"secret": True}, headers={"Cache-Control": "private, max-age=0"}
    )


client = TestClient(app)


def test_get_sets_date_vary_and_cache_status():
    response = client.get("/items/")
    assert response.status_code == 200, response.text
    assert is_valid_http_date(response.headers["date"])
    assert "Accept" in response.headers["vary"]
    assert response.headers["x-cache-status"] == "MISS"


def test_post_also_sets_date_and_cache_status():
    response = client.post("/items/")
    assert response.status_code == 200, response.text
    assert is_valid_http_date(response.headers["date"])
    assert response.headers["x-cache-status"] == "MISS"


def test_404_sets_date_and_cache_status():
    response = client.get("/missing")
    assert response.status_code == 404
    assert is_valid_http_date(response.headers["date"])
    assert response.headers["x-cache-status"] == "MISS"


def test_existing_vary_is_merged():
    negotiate = FastAPI()
    negotiate.add_middleware(CacheControlMiddleware)

    @negotiate.get("/negotiate/")
    def read_negotiate():
        return JSONResponse({"ok": True}, headers={"Vary": "Accept-Language"})

    response = TestClient(negotiate).get("/negotiate/")
    assert response.status_code == 200, response.text
    assert response.headers["vary"] == "Accept-Language, Accept"
