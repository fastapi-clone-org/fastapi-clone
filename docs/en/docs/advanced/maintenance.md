# Advanced Maintenance { #advanced-maintenance }

The tutorial shows how to add [`MaintenanceMiddleware`](../tutorial/maintenance.md).

Helpers live in `fastapi.maintenance`:

* `resolve_retry_after()` clamps values below 1 to 60.
* `resolve_allow_paths()` applies the default `/health`, `/openapi.json`, `/docs` list when `allow_paths` is omitted.
* `is_allowed_path()` does exact path matching.
* `maintenance_payload()` returns `{"detail": "Service unavailable"}`.

WebSocket scopes always pass through. Blocked HTTP requests must not invoke the path operation.
