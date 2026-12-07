# Advanced Access Log { #advanced-access-log }

The tutorial shows how to add [`AccessLogMiddleware`](../tutorial/access-log.md).

Helpers live in `fastapi.access_log`:

* `resolve_request_id()` reuses a valid `X-Request-ID` or generates a UUID4.
* `redact_headers()` removes secrets from `Authorization` and `Cookie`.
* `redact_query_string()` removes `token`, `api_key`, and `password` query values.
* `build_access_log_record()` builds the JSON object written for each request.

The middleware accepts:

* `exclude_paths` - paths that should not be logged.
* `sink` - optional callable that receives the log record. Defaults to the FastAPI logger.
