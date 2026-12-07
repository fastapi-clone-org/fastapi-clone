# Cache Control { #cache-control }

You can add HTTP caching headers with `CacheControlMiddleware`.

The middleware is opt-in. Add it with `app.add_middleware()`.

{* ../../docs_src/cache_control/tutorial001_py310.py hl[2,5] *}

## Default GET and HEAD { #default-get-and-head }

Successful GET and HEAD responses get:

```text
Cache-Control: public, max-age=60
```

## Custom `max_age` { #custom-max-age }

Pass `max_age` to change the default of 60 seconds:

{* ../../docs_src/cache_control/tutorial002_py310.py hl[5] *}

That example uses `Cache-Control: public, max-age=300`.

## Mutating methods { #mutating-methods }

POST, PUT, PATCH, and DELETE responses get `Cache-Control: no-store`.

{* ../../docs_src/cache_control/tutorial003_py310.py hl[9:11] *}

## Preserve a route header { #preserve-a-route-header }

If a path operation already set `Cache-Control`, the middleware leaves that value unchanged.

{* ../../docs_src/cache_control/tutorial003_py310.py hl[14:18] *}
