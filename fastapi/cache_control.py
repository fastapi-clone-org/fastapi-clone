CACHE_CONTROL_HEADER = "cache-control"
DEFAULT_MAX_AGE = 60
MUTATING_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


def format_public_cache_control(max_age: int = DEFAULT_MAX_AGE) -> str:
    return f"public, max-age={max_age}"


def format_no_store() -> str:
    return "no-store"


def is_mutating_method(method: str) -> bool:
    return method.upper() in MUTATING_METHODS


def should_set_default_cache_control(
    method: str, existing: str | None, status_code: int
) -> bool:
    del method, existing, status_code
    return False
