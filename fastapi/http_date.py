from datetime import datetime, timezone
from email.utils import format_datetime, parsedate_to_datetime

HTTP_DATE_HEADER = "date"


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def format_http_date(value: datetime | None = None) -> str:
    moment = value if value is not None else utcnow()
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return format_datetime(moment.astimezone(timezone.utc), usegmt=True)


def parse_http_date(value: str | None) -> datetime | None:
    if value is None or not value.strip():
        return None
    try:
        parsed = parsedate_to_datetime(value)
    except (TypeError, ValueError, IndexError):
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def is_valid_http_date(value: str | None) -> bool:
    return parse_http_date(value) is not None
