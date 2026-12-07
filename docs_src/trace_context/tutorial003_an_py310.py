from typing import Annotated

from fastapi import FastAPI, Query, Request
from fastapi.middleware.trace_context import TraceContextMiddleware

app = FastAPI()
app.add_middleware(TraceContextMiddleware)


@app.get("/trace")
async def read_trace(
    request: Request, q: Annotated[str | None, Query()] = None
):
    return {
        "trace_id": request.state.trace_id,
        "span_id": request.state.span_id,
        "q": q,
    }
