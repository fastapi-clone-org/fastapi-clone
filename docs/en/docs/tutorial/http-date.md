# HTTP Date { #http-date }

`CacheControlMiddleware` sets a `Date` header on every HTTP response when the route did not already set one.

The value is an RFC 9110 HTTP-date in GMT.

{* ../../docs_src/http_date/tutorial001_py310.py hl[5,9] *}

Helpers live in `fastapi.http_date`:

* `format_http_date()` builds the header.
* `parse_http_date()` parses it back to UTC.
* `is_valid_http_date()` checks the format.
