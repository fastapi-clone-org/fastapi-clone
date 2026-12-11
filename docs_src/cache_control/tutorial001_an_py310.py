from typing import Annotated

from fastapi import FastAPI, Query
from fastapi.middleware.cache_control import CacheControlMiddleware

app = FastAPI()
app.add_middleware(CacheControlMiddleware)


@app.get("/items/")
async def read_items(q: Annotated[str | None, Query()] = None):
    return [{"name": "Plumbus", "q": q}]
