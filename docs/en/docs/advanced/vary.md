# Vary { #vary }

Content negotiation needs a `Vary` header so caches do not mix representations.

`CacheControlMiddleware` merges `Accept` into `Vary`. If the route already sent `Vary: Accept-Language`, the result is:

```text
Vary: Accept-Language, Accept
```

{* ../../docs_src/vary/tutorial001_py310.py hl[11] *}

Helpers live in `fastapi.vary`: `split_vary()`, `merge_vary()`, `with_accept()`.
