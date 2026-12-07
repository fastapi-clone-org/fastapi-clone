# Trace Context { #trace-context }

You can propagate [W3C Trace Context](https://www.w3.org/TR/trace-context/) on every HTTP request.

This lets a caller pass a `traceparent` header, and lets your path operations read the same value from `request.state.traceparent`.

## Use `TraceContextMiddleware` { #use-tracecontextmiddleware }

{* ../../docs_src/trace_context/tutorial001_py310.py hl[2,5] *}

## Reuse a valid `traceparent` { #reuse-a-valid-traceparent }

A valid `traceparent` looks like:

```text
00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01
```

That is version `00`, a 32-hex trace-id, a 16-hex parent-id, and 2-hex flags. The trace-id and parent-id must not be all zeros.

When the incoming header is valid, the middleware reuses it for the rest of the request and on the response.

## Generate when missing or invalid { #generate-when-missing-or-invalid }

If `traceparent` is missing, empty, malformed, or uses an all-zero id, the middleware generates a new `00` traceparent and uses that instead.

## `request.state.traceparent` { #requeststatetraceparent }

Path operations can read the chosen value:

{* ../../docs_src/trace_context/tutorial001_py310.py hl[10] *}

## Response header { #response-header }

Every HTTP response includes `traceparent` set to that same value, including 404 responses.

{* ../../docs_src/trace_context/tutorial002_py310.py hl[5,10] *}

## Identifiers and tracestate { #identifiers-and-tracestate }

The same middleware also sets `request.state.trace_id`, `request.state.span_id`, and optional `tracestate`. Read more in [Trace State](tracestate.md) and [Trace IDs](trace-ids.md).
