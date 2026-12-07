from fastapi import FastAPI
from fastapi.middleware.access_log import AccessLogMiddleware

app = FastAPI()
app.add_middleware(
    AccessLogMiddleware,
    exclude_paths=["/openapi.json", "/docs", "/redoc"],
)


@app.get("/items/")
async def read_items():
    return [{"item_id": "Foo"}]


@app.get("/health")
async def health():
    return {"status": "ok"}
