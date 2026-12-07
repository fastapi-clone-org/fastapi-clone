# Trace State how-to { #trace-state-how-to }

Read `trace_id` and `span_id` from `request.state` after adding `TraceContextMiddleware`.

```Python
from fastapi import FastAPI, Request
from fastapi.middleware.trace_context import TraceContextMiddleware

app = FastAPI()
app.add_middleware(TraceContextMiddleware)


@app.get("/trace")
async def read_trace(request: Request):
    return {
        "trace_id": request.state.trace_id,
        "span_id": request.state.span_id,
        "tracestate": request.state.tracestate,
    }
```

Pass a valid `tracestate` header to have it echoed on the response. Omit it, or send an invalid value, to leave that header off the response.

A valid header is a comma-separated list of `key=value` members, at most 512 characters and 32 members. Keys start with a lowercase letter or digit.

If you omit `TraceContextMiddleware`, FastAPI does not set these attributes and does not add `traceparent` or `tracestate` response headers.
