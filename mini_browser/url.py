import os
import socket
import ssl

SOCKET: dict[tuple[str, str, int], socket.socket] = {}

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


    def request(self) -> str:
        if self.scheme == "file":
            return open(os.path.expanduser(self.path), encoding = "utf-8").read()
        if self.scheme == "data":
            return self.data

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
        }
        request = f"GET {self.path} HTTP/1.1\r\n"
        request += "".join(f"{key}: {value}\r\n" for key, value in headers.items())
        request += "\r\n"
        s.send(request.encode("utf8"))
        response = s.makefile("rb")
        statusline = response.readline().decode("utf8")
        version, status, explanation = statusline.split(" ", 2)
        response_headers = {}
        while True:
            line = response.readline().decode("utf8")
            if line == "\r\n": break
            header, value = line.split(":", 1)
            response_headers[header.casefold()] = value.strip()
        assert "transfer-encoding" not in response_headers
        assert "content-encoding" not in response_headers
        content = response.read(int(response_headers["content-length"])).decode("utf8")
        SOCKET[socketKey] = s
        return content
