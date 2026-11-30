from mini_browser.url.models import (
    BlankTarget,
    DataTarget,
    FileTarget,
    HttpTarget,
    ServerKey,
    URLTarget,
)


def parse_data(raw: str) -> DataTarget | None:
    if not raw.startswith("data:"):
        return None
    media_type, data = raw.removeprefix("data:").split(",", 1)
    return DataTarget(media_type=media_type, data=data)


def parse_file(raw: str) -> FileTarget | None:
    if not raw.startswith("file:"):
        return None
    path = raw.removeprefix("file://")
    return FileTarget(path=path)


def parse_http(raw: str) -> HttpTarget | None:
    scheme, sep, rest = raw.partition("://")
    if not sep:
        return None
    match scheme:
        case "http" | "https":
            authority, _, path = rest.partition("/")
            path = "/" + path
            host, has_port, raw_port = authority.partition(":")
            if host == "":
                return None
            port = int(raw_port) if has_port else (80 if scheme == "http" else 443)
        case _:
            return None
    return HttpTarget(server=ServerKey(scheme=scheme, host=host, port=port), path=path)


def parse_target(raw: str) -> URLTarget:
    try:
        target = parse_data(raw) or parse_file(raw) or parse_http(raw)
    except ValueError:
        return BlankTarget()
    return target or BlankTarget()
