from typing import Annotated

from fastapi import FastAPI, Query
from fastapi.middleware.access_log import AccessLogMiddleware

app = FastAPI()
app.add_middleware(AccessLogMiddleware)


@app.get("/items/")
async def read_items(q: Annotated[str | None, Query()] = None):
    return [{"item_id": "Foo", "q": q}]
