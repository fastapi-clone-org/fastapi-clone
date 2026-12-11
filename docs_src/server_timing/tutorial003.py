from fastapi import FastAPI
from fastapi.middleware.server_timing import ServerTimingMiddleware

app = FastAPI()
app.add_middleware(
    ServerTimingMiddleware,
    exclude_paths=["/health", "/openapi.json"],
)


@app.get("/items/")
async def read_items():
    return [{"name": "Plumbus"}]


@app.get("/health")
async def health():
    return {"status": "ok"}
