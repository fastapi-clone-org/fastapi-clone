import re

TRACESTATE_HEADER = "tracestate"
TRACESTATE_MAX_LENGTH = 512
TRACESTATE_MAX_MEMBERS = 32
TRACESTATE_MEMBER_PATTERN = re.compile(
    r"^[a-z0-9][a-z0-9_\-*/]{0,255}=[\x20-\x2b\x2d-\x3c\x3e-\x7e]{1,256}$"
)


def split_tracestate(value: str) -> list[str]:
    return [member.strip() for member in value.split(",")]


def is_valid_tracestate(value: str | None) -> bool:
    if value is None:
        return False
    stripped = value.strip()
    if not stripped or len(stripped) > TRACESTATE_MAX_LENGTH:
        return False
    members = split_tracestate(stripped)
    if not members or any(not member for member in members):
        return False
    if len(members) > TRACESTATE_MAX_MEMBERS:
        return False
    return all(TRACESTATE_MEMBER_PATTERN.fullmatch(member) for member in members)


def parse_tracestate_members(value: str) -> list[tuple[str, str]]:
    if not is_valid_tracestate(value):
        raise ValueError("Invalid tracestate")
    members: list[tuple[str, str]] = []
    for member in split_tracestate(value.strip()):
        key, raw_value = member.split("=", 1)
        members.append((key, raw_value))
    return members


def format_tracestate(members: list[tuple[str, str]]) -> str:
    formatted = ",".join(f"{key}={value}" for key, value in members)
    if not is_valid_tracestate(formatted):
        raise ValueError("Invalid tracestate members")
    return formatted


def resolve_tracestate(header_value: str | None) -> str | None:
    if is_valid_tracestate(header_value):
        assert header_value is not None
        return header_value.strip()
    return None
