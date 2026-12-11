# Advanced Max Body Size { #advanced-max-body-size }

The tutorial shows how to add [`MaxBodySizeMiddleware`](../tutorial/max-body-size.md).

Helpers live in `fastapi.max_body_size`:

* `resolve_max_body_bytes()` returns the default 1 MiB when the value is missing or less than 1.
* `parse_content_length()` reads a non-negative integer `Content-Length`, or `None` when it is missing or invalid.
* `content_length_exceeds_limit()` is true when `Content-Length` is already over the limit.
* `read_limited_body()` buffers `http.request` chunks and returns `None` when the running total exceeds the limit.
* `replay_body()` replays a buffered body as a single `http.request` message so the path operation can still call `request.body()`.
* `send_too_large()` sends the JSON 413 response.

Safe methods are `GET`, `HEAD`, and `OPTIONS`. WebSocket scopes are not limited.
