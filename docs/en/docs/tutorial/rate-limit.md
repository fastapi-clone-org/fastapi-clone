# Rate Limiting { #rate-limiting }

You can limit how many HTTP requests a client is allowed to make in a time window.

This is useful when you want to protect an API from accidental floods or aggressive clients, and when you want those clients to see standard rate-limit headers.

## Use `RateLimitMiddleware` { #use-ratelimitmiddleware }

Import `RateLimitMiddleware` and add it with `app.add_middleware()`.

{* ../../docs_src/rate_limit/tutorial001.py hl[2,6:11] *}

The following arguments are supported:

* `requests` - Maximum number of counted requests per client key in one window. Defaults to `60`.
* `window_seconds` - Length of the fixed window in seconds. Defaults to `60`.
* `exclude_paths` - Paths that are not counted and never receive a 429 from this middleware. They also do not get `X-RateLimit-*` or `Retry-After` headers from it.

## Client key { #client-key }

The middleware identifies a client like this:

* If the request has a valid `X-Client-ID` header (1 to 128 characters matching `[A-Za-z0-9._-]`), that value is the key.
* Otherwise the key is the client host.

Two different valid `X-Client-ID` values do not share a quota.

## Allowed responses { #allowed-responses }

When the client is still inside the limit, the path operation runs normally. The response keeps its original status code and body, and the middleware adds:

* `X-RateLimit-Limit` - the window maximum.
* `X-RateLimit-Remaining` - requests left in the current window after this one.
* `X-RateLimit-Reset` - UNIX timestamp when the current window resets.

## Exceeded limit { #exceeded-limit }

When the key is over the limit, the middleware does not call the path operation. It returns:

* HTTP `429`
* JSON `{"detail": "Rate limit exceeded"}`
* `Retry-After` set to whole seconds remaining in the window, at least `1`
* the same `X-RateLimit-*` headers, with `X-RateLimit-Remaining` set to `0`

You can also raise `RateLimitExceeded` in your own code. FastAPI registers a default handler that returns the same JSON body and headers.

## Opt-in { #opt-in }

Rate limiting is not enabled until you add `RateLimitMiddleware`. Apps that do not add it do not send these headers and do not return 429 from this feature.
