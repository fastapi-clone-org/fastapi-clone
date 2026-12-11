from fastapi import FastAPI, Request
from fastapi.middleware.trace_context import TraceContextMiddleware

app = FastAPI()
app.add_middleware(TraceContextMiddleware)


@app.get("/health")
async def health(request: Request):
    return {"status": "ok", "traceparent": request.state.traceparent}
