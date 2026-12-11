# Trace Context how-to { #trace-context-how-to }

Add `TraceContextMiddleware` so every request has a W3C `traceparent`.

```Python
from fastapi import FastAPI, Request
from fastapi.middleware.trace_context import TraceContextMiddleware

app = FastAPI()
app.add_middleware(TraceContextMiddleware)


@app.get("/")
async def root(request: Request):
    return {"traceparent": request.state.traceparent}
```

Valid incoming `traceparent` values are reused. Missing or invalid values are replaced with a generated `00` traceparent. The same value is returned on the response.
