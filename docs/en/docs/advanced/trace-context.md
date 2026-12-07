# Advanced Trace Context { #advanced-trace-context }

The tutorial shows how to add [`TraceContextMiddleware`](../tutorial/trace-context.md).

Helpers live in `fastapi.trace_context`:

* `is_valid_traceparent()` checks W3C version `00` format and rejects all-zero ids.
* `generate_traceparent()` creates a new `00-{trace-id}-{parent-id}-{flags}` value.
* `resolve_traceparent()` reuses a valid header or generates a new one.

The middleware stores the chosen value on `request.state.traceparent` and sets the `traceparent` response header.

It also stores `trace_id`, `span_id`, and optional `tracestate`. See [Advanced Trace State](tracestate.md).
