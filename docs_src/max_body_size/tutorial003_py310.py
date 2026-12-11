from fastapi import FastAPI, Request
from fastapi.middleware.max_body_size import MaxBodySizeMiddleware

app = FastAPI()
app.add_middleware(
    MaxBodySizeMiddleware,
    max_body_bytes=16,
    exclude_paths=["/health", "/ingest/"],
)


@app.post("/upload/")
async def upload(request: Request):
    body = await request.body()
    return {"bytes": len(body)}


@app.post("/ingest/")
async def ingest(request: Request):
    body = await request.body()
    return {"bytes": len(body)}


@app.get("/health")
async def health():
    return {"status": "ok"}
