CACHE_STATUS_HEADER = "x-cache-status"
CACHE_STATUS_MISS = "MISS"
CACHE_STATUS_HIT = "HIT"
CACHE_STATUS_BYPASS = "BYPASS"

VALID_CACHE_STATUSES = {
    CACHE_STATUS_MISS,
    CACHE_STATUS_HIT,
    CACHE_STATUS_BYPASS,
}


def is_valid_cache_status(value: str | None) -> bool:
    if value is None:
        return False
    return value.strip().upper() in VALID_CACHE_STATUSES


def resolve_cache_status(value: str | None = None) -> str:
    if value is None or not is_valid_cache_status(value):
        return CACHE_STATUS_MISS
    return value.strip().upper()
