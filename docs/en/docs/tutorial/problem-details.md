# Problem Details { #problem-details }

You can return HTTP errors as [RFC 9457 Problem Details](https://www.rfc-editor.org/rfc/rfc9457) JSON objects.

This gives clients a consistent machine-readable error shape: `type`, `title`, `status`, `detail`, and `instance`.

## Use `ProblemDetailsMiddleware` { #use-problemdetailsmiddleware }

Add `ProblemDetailsMiddleware` so `HTTPException` and validation errors are converted to `application/problem+json`.

{* ../../docs_src/problem_details/tutorial001_py310.py hl[2,5] *}

If the client requests a missing item, the response `Content-Type` is `application/problem+json` and the body looks like:

```JSON
{
  "type": "about:blank",
  "title": "Not Found",
  "status": 404,
  "detail": "Item not found",
  "instance": "/items/bar"
}
```

`instance` is the request path. `title` is the standard HTTP reason phrase for the status. `type` defaults to `about:blank`.

## Validation errors { #validation-errors }

Request validation failures (`422`) use the same media type. The original validation issues are included in `errors`.

{* ../../docs_src/problem_details/tutorial002_py310.py hl[2,6] *}

## Custom `type` URI { #custom-type-uri }

Pass `type_uri` to set the Problem Details `type` field.

{* ../../docs_src/problem_details/tutorial003_py310.py hl[5:8] *}

## Opt-in { #opt-in }

This is not enabled by default. Apps that do not add `ProblemDetailsMiddleware` keep the usual `application/json` body `{"detail": ...}`.
