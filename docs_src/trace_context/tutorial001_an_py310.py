from typing import Annotated

from fastapi import FastAPI, Query, Request
from fastapi.middleware.trace_context import TraceContextMiddleware

app = FastAPI()
app.add_middleware(TraceContextMiddleware)


@app.get("/items/")
async def read_items(
    request: Request, q: Annotated[str | None, Query()] = None
):
    return {"traceparent": request.state.traceparent, "q": q}
