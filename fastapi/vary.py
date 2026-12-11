VARY_HEADER = "vary"
DEFAULT_VARY_TOKEN = "Accept"


def split_vary(value: str | None) -> list[str]:
    if value is None or not value.strip():
        return []
    tokens: list[str] = []
    seen: set[str] = set()
    for raw in value.split(","):
        token = raw.strip()
        if not token:
            continue
        key = token.lower()
        if key in seen:
            continue
        seen.add(key)
        tokens.append(token)
    return tokens


def merge_vary(*values: str | None) -> str:
    tokens: list[str] = []
    seen: set[str] = set()
    for value in values:
        for token in split_vary(value):
            key = token.lower()
            if key in seen:
                continue
            seen.add(key)
            tokens.append(token)
    return ", ".join(tokens)


def with_accept(existing: str | None) -> str:
    return merge_vary(existing, DEFAULT_VARY_TOKEN)
