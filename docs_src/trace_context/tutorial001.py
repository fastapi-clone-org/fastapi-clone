from fastapi import FastAPI, Request
from fastapi.middleware.trace_context import TraceContextMiddleware

app = FastAPI()
app.add_middleware(TraceContextMiddleware)


@app.get("/items/")
async def read_items(request: Request):
    return {"traceparent": request.state.traceparent}
