# Maintenance { #maintenance }

You can put a FastAPI app into maintenance mode so clients receive a standard 503 instead of hitting your path operations.

Add opt-in `MaintenanceMiddleware`:

{* ../../docs_src/maintenance/tutorial001_py310.py hl[2,5] *}

When `enabled=True`, every HTTP request except the allow list is rejected **before** the path operation runs. The response is:

* Status `503`
* JSON `{"detail": "Service unavailable"}`
* `Retry-After` set to the configured delay in seconds (default `60`)

`/health` stays up so load balancers can still probe the process.

## Disabled by default { #disabled-by-default }

If you omit `enabled`, or set `enabled=False`, the middleware does not change status codes or bodies.

{* ../../docs_src/maintenance/tutorial002_py310.py hl[5] *}

## Retry-After and allow paths { #retry-after-and-allow-paths }

Pass `retry_after` for delay-seconds (not an HTTP-date). Values less than `1` fall back to `60`.

Pass `allow_paths` to keep extra routes available. The default list is `/health`, `/openapi.json`, and `/docs`. An empty list means nothing is allowed.

{* ../../docs_src/maintenance/tutorial003_py310.py hl[5:10] *}
