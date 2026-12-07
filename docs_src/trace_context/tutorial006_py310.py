from fastapi import FastAPI, Request
from fastapi.middleware.trace_context import TraceContextMiddleware

app = FastAPI()
app.add_middleware(TraceContextMiddleware)


@app.get("/sampled")
async def read_sampled(request: Request):
    flags = request.state.traceparent.rsplit("-", 1)[-1]
    return {"flags": flags, "trace_id": request.state.trace_id}
