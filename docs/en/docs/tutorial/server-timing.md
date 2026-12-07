# Server Timing { #server-timing }

You can report how long a request took with the `Server-Timing` header.

Add opt-in `ServerTimingMiddleware`:

{* ../../docs_src/server_timing/tutorial001_py310.py hl[2,5] *}

Every HTTP response then includes a metric named `app` with `dur` in milliseconds:

```text
Server-Timing: app;dur=1.250
```

## Custom metric name { #custom-metric-name }

Pass `metric_name` to change `app`:

{* ../../docs_src/server_timing/tutorial002_py310.py hl[5] *}

That example emits `fastapi;dur=...`.

## Exclude paths { #exclude-paths }

Paths in `exclude_paths` do not get a `Server-Timing` header.

{* ../../docs_src/server_timing/tutorial003_py310.py hl[5:8] *}

## Append to an existing header { #append-to-an-existing-header }

If a path operation already set `Server-Timing`, the middleware appends its metric.

{* ../../docs_src/server_timing/tutorial004_py310.py hl[11:13] *}

The response looks like:

```text
Server-Timing: db;dur=12.500, app;dur=1.250
```
