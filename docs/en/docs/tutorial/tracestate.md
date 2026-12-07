# Trace State { #trace-state }

After `traceparent` is chosen, the middleware also exposes W3C identifiers and optional vendor `tracestate`.

## `trace_id` and `span_id` { #trace-id-and-span-id }

`request.state.trace_id` is the 32-hex trace-id. `request.state.span_id` is the 16-hex parent-id. See also [Trace IDs](trace-ids.md).

{* ../../docs_src/trace_context/tutorial003_py310.py hl[12:14] *}

## `tracestate` { #tracestate }

A valid incoming `tracestate` is copied to `request.state.tracestate` and to the response.

Missing or invalid `tracestate` is omitted from the response. `request.state.tracestate` is then `None`.

{* ../../docs_src/trace_context/tutorial004_py310.py hl[10] *}

A simple valid value looks like:

```text
vendorname=opaque-value
```

Multiple vendors are comma-separated:

```text
rojo=00f067aa0ba902b7,congo=t61rcWkgMzE
```

## Opt-out { #opt-out }

If you do not add `TraceContextMiddleware`, FastAPI does not set `traceparent` or `tracestate`, and it does not add `trace_id` / `span_id` on `request.state`.

{* ../../docs_src/trace_context/tutorial005_py310.py hl[1:8] *}
