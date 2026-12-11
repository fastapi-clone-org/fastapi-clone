# Max Body Size { #max-body-size }

You can reject HTTP requests whose body is larger than a limit.

Add opt-in `MaxBodySizeMiddleware`:

{* ../../docs_src/max_body_size/tutorial001_py310.py hl[2,5] *}

## Default limit { #default-limit }

The default limit is **1 MiB** (`1048576` bytes).

If `Content-Length` is already larger than the limit, the middleware returns `413` without calling the path operation.

If `Content-Length` is missing, it counts bytes while reading the body and returns `413` as soon as the limit is exceeded.

## Custom limit { #custom-limit }

Pass `max_body_bytes` to change the default:

{* ../../docs_src/max_body_size/tutorial002_py310.py hl[5] *}

A value less than `1` is treated as the default 1 MiB. The limit is per request.

## 413 response { #too-large-response }

Over-limit requests get:

* Status `413`
* JSON body `{"detail": "Request body too large"}`
* `Content-Type: application/json`

## Skip GET, HEAD, OPTIONS, and excluded paths { #skip-conditions }

GET, HEAD, and OPTIONS are never limited. Paths in `exclude_paths` skip the check. An empty body is always allowed.

{* ../../docs_src/max_body_size/tutorial003_py310.py hl[5:9] *}
