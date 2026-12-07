from fastapi import FastAPI, Request
from fastapi.middleware.trace_context import TraceContextMiddleware

app = FastAPI()
app.add_middleware(TraceContextMiddleware)


@app.get("/vendor")
async def read_vendor(request: Request):
    return {"tracestate": request.state.tracestate}
