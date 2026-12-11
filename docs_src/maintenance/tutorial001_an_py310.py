from typing import Annotated

from fastapi import FastAPI, Query
from fastapi.middleware.maintenance import MaintenanceMiddleware

app = FastAPI()
app.add_middleware(MaintenanceMiddleware, enabled=True)


@app.get("/items/")
async def read_items(q: Annotated[str | None, Query()] = None):
    return [{"name": "Plumbus", "q": q}]


@app.get("/health")
async def health():
    return {"status": "ok"}
