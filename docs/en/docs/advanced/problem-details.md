# Advanced Problem Details { #advanced-problem-details }

The tutorial shows how to add [`ProblemDetailsMiddleware`](../tutorial/problem-details.md).

You can also register the Problem Details exception handlers directly if you want that format without converting other JSON error responses.

```Python
from fastapi import FastAPI
from fastapi.exception_handlers import (
    problem_http_exception_handler,
    problem_validation_exception_handler,
)
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

app = FastAPI()

app.add_exception_handler(StarletteHTTPException, problem_http_exception_handler)
app.add_exception_handler(RequestValidationError, problem_validation_exception_handler)
```

The helpers live in `fastapi.problems`:

* `build_problem()` creates the RFC 9457 object.
* `problem_json_response()` returns an `application/problem+json` response.
* `json_payload_to_problem()` converts a FastAPI `{"detail": ...}` payload when possible.

Successful 2xx responses are never rewritten.
