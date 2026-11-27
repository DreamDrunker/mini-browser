import gzip
import os
import socket
import ssl
import time

SOCKET: dict[tuple[str, str, int], socket.socket] = {}
CACHE: dict[tuple[str, str, int, str], tuple[str, float | None]] = {}

class URL:
    def __init__(self, url: str) -> None:
        self.viewSource = False
        if url.startswith("view-source:"):
            _, url = url.split(":", 1)
            self.viewSource = True
        if url.startswith("data:"):
            self.scheme, url = url.split(":", 1)
            self.mediaType, self.data = url.split(",", 1)
            return
        self.scheme, url = url.split("://", 1)
        assert self.scheme in ["http", "https", "file"]


        if self.scheme == "file":
            self.path = url
            return
        elif self.scheme == "http":
            self.port = 80
        elif self.scheme == "https":
            self.port = 443

        if "/" not in url:
            url = url + "/"
        self.host, url = url.split("/", 1)
        if ":" in self.host:
            self.host, port = self.host.split(":", 1)
            self.port = int(port)
        self.path = "/" + url


    def request(self, max_redirects: int = 10) -> str:
        if max_redirects == 0:
            raise RuntimeError("Too many redirects")

        if self.scheme == "file":
            return open(os.path.expanduser(self.path), encoding = "utf-8").read()
        if self.scheme == "data":
            return self.data

        url = (self.scheme, self.host, self.port, self.path)
        if url in CACHE:
            cache_content, expired_at = CACHE[url]
            if expired_at is None or time.time() < expired_at:
                return cache_content
            del CACHE[url]
        socketKey = (self.scheme, self.host, self.port)
        if socketKey in SOCKET:
            s = SOCKET[socketKey]
        else:
            s = socket.socket(
                family = socket.AF_INET,
                type = socket.SOCK_STREAM,
                proto = socket.IPPROTO_TCP
            )
            s.connect((self.host, self.port))
            if self.scheme == "https":
                ctx = ssl.create_default_context()
                s = ctx.wrap_socket(s, server_hostname = self.host)

        headers = {
            "Host": self.host,
            "Connection": "keep-alive",
            "User-Agent": "MiniBrowser",
            "Accept-Encoding": "gzip"
        }
        request = f"GET {self.path} HTTP/1.1\r\n"
        request += "".join(f"{key}: {value}\r\n" for key, value in headers.items())
        request += "\r\n"
        s.send(request.encode("utf8"))
        SOCKET[socketKey] = s
        response = s.makefile("rb")
        statusline = response.readline().decode("utf8")
        version, status, explanation = statusline.split(" ", 2)
        response_headers: dict[str, str] = {}
        while True:
            line = response.readline().decode("utf8")
            if line == "\r\n": break
            header, value = line.split(":", 1)
            response_headers[header.casefold()] = value.strip()
        if response_headers.get("transfer-encoding") == "chunked":
            chunks: list[bytes] = []
            while True:
                size_line = response.readline().decode("utf8").strip()
                chunk_size = int(size_line.split(";", 1)[0], 16)
                if chunk_size == 0:
                    while response.readline() != b"\r\n":
                        pass
                    break
                chunks.append(response.read(chunk_size))
                response.readline()
            content = b"".join(chunks)
        else:
            content = response.read(int(response_headers.get("content-length", 0)))
        if response_headers.get("content-encoding") == "gzip":
            content = gzip.decompress(content)
        content = content.decode("utf8")
        cache_flag = response_headers.get("cache-control")
        if int(status) == 200:
            if cache_flag == "no-store":
                pass
            elif cache_flag is None:
                CACHE[url] = (content, None)
            elif cache_flag.startswith("max-age="):
                cache_flag, max_age =  cache_flag.split("=", 1)
                CACHE[url] = (content, time.time() + int(max_age))
        if 300 <= int(status) < 400:
            location_value: str = response_headers["location"]
            location: URL = URL(f"{self.scheme}://{self.host}:{self.port}{location_value}") if location_value.startswith("/") else URL(location_value)
            return location.request(max_redirects - 1)
        return content
