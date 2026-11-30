import os
from typing import final

from mini_browser.url.cache import read_cache, write_cache
from mini_browser.url.http_client import (
    HttpResponse,
    fetch_http,
)
from mini_browser.url.models import (
    BlankTarget,
    DataTarget,
    FileTarget,
    HttpTarget,
    URLTarget,
)
from mini_browser.url.parser import parse_target


@final
class URL:
    __slots__ = ("target", "view_source_flag")
    view_source_flag: bool
    target: URLTarget

    def __init__(self, url: str) -> None:
        self.view_source_flag = url.startswith("view-source:")
        target = parse_target(url.removeprefix("view-source:"))
        self.target = target

    def redirect(self, response: HttpResponse, max_redirects: int) -> str:
        assert isinstance(self.target, HttpTarget)
        location_str: str = response.headers["location"]
        redirect_location: URL = (
            URL(
                f"{self.target.server.scheme}://{self.target.server.host}:{self.target.server.port}{location_str}"
            )
            if location_str.startswith("/")
            else URL(location_str)
        )
        return redirect_location.request(max_redirects - 1)

    def request(self, max_redirects: int = 10) -> str:
        if max_redirects == 0:
            raise RuntimeError("Too many redirects")

        match self.target:
            case FileTarget(path=path):
                return open(os.path.expanduser(path), encoding="utf-8").read()
            case DataTarget(data=data):
                return data
            case BlankTarget():
                return ""
            case HttpTarget():
                pass

        cache = read_cache(self.target)
        if cache is not None:
            return cache
        response, content = fetch_http(target=self.target)
        write_cache(
            target=self.target,
            status=response.status,
            headers=response.headers,
            content=content,
        )
        if 300 <= response.status < 400:
            return self.redirect(response, max_redirects)
        return content
