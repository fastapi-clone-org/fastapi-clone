# Cache Control how-to { #cache-control-how-to }

Add `CacheControlMiddleware` so GET responses are cacheable and mutating responses are not.

```Python
from fastapi import FastAPI
from fastapi.middleware.cache_control import CacheControlMiddleware

app = FastAPI()
app.add_middleware(CacheControlMiddleware, max_age=60)


@app.get("/items/")
async def read_items():
    return [{"name": "Plumbus"}]
```

* GET/HEAD → `Cache-Control: public, max-age=60` (or your `max_age`).
* POST/PUT/PATCH/DELETE → `Cache-Control: no-store`.
* A route-supplied `Cache-Control` is left unchanged.

The same middleware always sets an RFC 9110 `Date` header, merges `Vary: Accept`, and sets `X-Cache-Status: MISS`.
