# Maintenance how-to { #maintenance-how-to }

Take an app offline for deploys while leaving health checks up.

```Python
from fastapi import FastAPI
from fastapi.middleware.maintenance import MaintenanceMiddleware

app = FastAPI()
app.add_middleware(
    MaintenanceMiddleware,
    enabled=True,
    retry_after=120,
    allow_paths=["/health", "/openapi.json", "/docs"],
)
```

Blocked requests return `503` with `{"detail": "Service unavailable"}` and `Retry-After: 120` before the route runs. `/health` continues to return its normal JSON.
