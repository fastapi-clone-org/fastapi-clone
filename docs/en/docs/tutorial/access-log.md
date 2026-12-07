# Access Log { #access-log }

You can emit one structured JSON log line for every HTTP request.

This is useful when you want to search `method`, `path`, `status_code`, `duration_ms`, and `request_id` in your log backend.

## Use `AccessLogMiddleware` { #use-accesslogmiddleware }

{* ../../docs_src/access_log/tutorial001_py310.py hl[2,5] *}

Each counted request logs a JSON object with:

* `method`
* `path`
* `status_code`
* `duration_ms`
* `request_id`

## Request id { #request-id }

If the client sends a valid `X-Request-ID` header (1 to 128 characters matching `[A-Za-z0-9._-]`), that value is logged as `request_id`.

If the header is missing or invalid, the middleware generates a UUID4.

## Redaction { #redaction }

`Authorization` and `Cookie` header values are replaced with `[REDACTED]`.

Query values named `token`, `api_key`, or `password` are also replaced with `[REDACTED]` in the logged path.

## Exclude paths { #exclude-paths }

Pass `exclude_paths` so those routes produce no log line.

{* ../../docs_src/access_log/tutorial002_py310.py hl[5:8] *}

## Custom sink { #custom-sink }

Pass `sink` to receive each log record. If you omit it, records go to the FastAPI logger at INFO.

{* ../../docs_src/access_log/tutorial003_py310.py hl[4:12] *}
