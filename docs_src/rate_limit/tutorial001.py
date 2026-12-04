from fastapi import FastAPI
from fastapi.middleware.rate_limit import RateLimitMiddleware

app = FastAPI()

app.add_middleware(
    RateLimitMiddleware,
    requests=60,
    window_seconds=60,
    exclude_paths=["/openapi.json", "/docs", "/redoc"],
)


@app.get("/items/")
async def read_items():
    return [{"item_id": "Foo"}]
