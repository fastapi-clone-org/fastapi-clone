# Trace IDs { #trace-ids }

`TraceContextMiddleware` splits the chosen `traceparent` into `trace_id` and `span_id`.

Those values are always present when the middleware is installed. They come from either the reused header or a generated one.

{* ../../docs_src/trace_context/tutorial003_py310.py hl[12:14] *}

You can also parse a `traceparent` string with `fastapi.trace_ids.parse_trace_ids()`.
