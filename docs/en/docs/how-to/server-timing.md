# Server Timing how-to { #server-timing-how-to }

Add `ServerTimingMiddleware` so clients and CDNs can read request duration.

```Python
from fastapi import FastAPI
from fastapi.middleware.server_timing import ServerTimingMiddleware

app = FastAPI()
app.add_middleware(
    ServerTimingMiddleware,
    metric_name="app",
    exclude_paths=["/health", "/openapi.json"],
)
```

* Default metric name is `app`.
* `dur` is milliseconds with three decimal places.
* Excluded paths skip the header entirely.
* A route-supplied `Server-Timing` value is kept and the middleware metric is appended.
