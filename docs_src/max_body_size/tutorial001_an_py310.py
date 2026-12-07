from typing import Annotated

from fastapi import FastAPI, Query, Request
from fastapi.middleware.max_body_size import MaxBodySizeMiddleware

app = FastAPI()
app.add_middleware(MaxBodySizeMiddleware)


@app.post("/upload/")
async def upload(
    request: Request, q: Annotated[str | None, Query()] = None
):
    body = await request.body()
    return {"bytes": len(body), "q": q}
