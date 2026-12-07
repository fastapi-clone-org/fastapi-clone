from fastapi import FastAPI, Request
from fastapi.middleware.trace_context import TraceContextMiddleware

app = FastAPI()
app.add_middleware(TraceContextMiddleware)


@app.get("/trace")
async def read_trace(request: Request):
    return {
        "traceparent": request.state.traceparent,
        "trace_id": request.state.trace_id,
        "span_id": request.state.span_id,
    }
