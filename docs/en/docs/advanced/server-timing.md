# Advanced Server Timing { #advanced-server-timing }

The tutorial shows how to add [`ServerTimingMiddleware`](../tutorial/server-timing.md).

Helpers live in `fastapi.server_timing`:

* `format_server_timing_metric()` builds `name;dur=1.250`.
* `append_server_timing()` joins an existing header with a new metric.
* `resolve_metric_name()` accepts `[A-Za-z][A-Za-z0-9._-]{0,63}` and falls back to `app`.
* `parse_dur_ms()` reads a metric duration from a header.

Duration is milliseconds from request start until `http.response.start`, including 404 responses. WebSocket scopes are not timed.
