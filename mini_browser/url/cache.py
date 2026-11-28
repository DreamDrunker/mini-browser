import time
from dataclasses import dataclass

from mini_browser.url.models import HttpTarget


# expires_at为None时，无限期缓存
@dataclass(frozen=True)
class CacheEntry:
    content: str
    expires_at: float | None


CACHE: dict[HttpTarget, CacheEntry] = {}


def read_cache(target: HttpTarget) -> str | None:
    cache = CACHE.get(target)
    if cache is None:
        return None
    # 缓存无时限 or 缓存未过期
    if cache.expires_at is None or time.time() < cache.expires_at:
        return cache.content
    # 缓存过期
    del CACHE[target]
    return None


def write_cache(
    target: HttpTarget, status: int, headers: dict[str, str], content: str
) -> None:
    # 仅在状态码返回200时进行缓存
    if status == 200:
        cache_value = headers.get("cache-control")
        if cache_value is None:
            CACHE[target] = CacheEntry(content=content, expires_at=None)
        elif cache_value == "no-store":
            pass
        elif cache_value.startswith("max-age="):
            max_age = float(cache_value.removeprefix("max-age="))
            if max_age == 0:
                return
            CACHE[target] = CacheEntry(
                content=content, expires_at=time.time() + max_age
            )
