# Advanced Trace State { #advanced-trace-state }

Helpers for identifiers live in `fastapi.trace_ids`:

* `parse_trace_id()` returns the 32-hex trace-id from a valid `traceparent`.
* `parse_span_id()` returns the 16-hex parent-id.
* `parse_trace_flags()` returns the 2-hex flags.
* `parse_trace_ids()` returns a `TraceIds` object with all three parts.
* `is_sampled()` is true when the sampled flag bit is set.

Helpers for vendor state live in `fastapi.tracestate`:

* `is_valid_tracestate()` accepts comma-separated `key=value` members up to 512 characters and 32 members.
* `parse_tracestate_members()` splits a valid header into `(key, value)` pairs.
* `format_tracestate()` joins members back into a header.
* `resolve_tracestate()` returns the header when valid, otherwise `None`.

Invalid `tracestate` is never copied to the response.
