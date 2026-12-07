# Max Body Size how-to { #max-body-size-how-to }

Reject oversized POST bodies while leaving health checks and GET requests alone.

```Python
from fastapi import FastAPI, Request
from fastapi.middleware.max_body_size import MaxBodySizeMiddleware

app = FastAPI()
app.add_middleware(
    MaxBodySizeMiddleware,
    max_body_bytes=1_048_576,
    exclude_paths=["/health", "/ingest/"],
)


@app.post("/upload/")
async def upload(request: Request):
    body = await request.body()
    return {"bytes": len(body)}
```

* Default limit is 1 MiB.
* Over-limit requests return `413` with `{"detail": "Request body too large"}`.
* GET, HEAD, OPTIONS, empty bodies, and `exclude_paths` skip the limit.
