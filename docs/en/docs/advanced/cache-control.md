# Advanced Cache Control { #advanced-cache-control }

`CacheControlMiddleware` is documented in the [tutorial](../tutorial/cache-control.md).

Helpers live in `fastapi.cache_control`:

* `format_public_cache_control(max_age)` returns `public, max-age={max_age}`.
* `format_no_store()` returns `no-store`.
* `is_mutating_method()` is true for POST, PUT, PATCH, and DELETE.
* `should_set_default_cache_control()` decides whether the default GET policy applies.

The middleware also adds `Date`, `Vary: Accept`, and `X-Cache-Status`. See [HTTP Date](../tutorial/http-date.md) and [Vary](vary.md).
