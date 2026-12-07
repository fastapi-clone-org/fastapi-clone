from typing import Annotated

from fastapi import FastAPI, Query
from fastapi.middleware.server_timing import ServerTimingMiddleware

app = FastAPI()
app.add_middleware(ServerTimingMiddleware)


@app.get("/items/")
async def read_items(q: Annotated[str | None, Query()] = None):
    return [{"name": "Plumbus", "q": q}]
