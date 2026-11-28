import gzip
import socket
import ssl
from dataclasses import dataclass

from mini_browser.url.models import HttpTarget, ServerKey

type Headers = dict[str, str]


@dataclass(frozen=True)
class HttpResponse:
    status: int
    headers: Headers
    body: bytes


SOCKET: dict[ServerKey, socket.socket] = {}


def get_socket(target: HttpTarget) -> socket.socket:
    if target.server in SOCKET:
        return SOCKET[target.server]
    s = socket.socket(
        family=socket.AF_INET, type=socket.SOCK_STREAM, proto=socket.IPPROTO_TCP
    )
    s.connect((target.server.host, target.server.port))
    if target.server.scheme == "https":
        ctx = ssl.create_default_context()
        s = ctx.wrap_socket(sock=s, server_hostname=target.server.host)
    return s


def send_request(s: socket.socket, target: HttpTarget) -> None:
    headers: Headers = {
        "Host": target.server.host,
        "Connection": "keep-alive",
        "User-Agent": "MiniBrowser",
        "Accept-Encoding": "gzip",
    }
    request = f"GET {target.path} HTTP/1.1\r\n"
    request += "".join(f"{key}: {value}\r\n" for key, value in headers.items())
    request += "\r\n"
    _ = s.send(request.encode("utf8"))
    SOCKET[target.server] = s


def read_response(s: socket.socket) -> HttpResponse:
    response = s.makefile("rb")
    status_line = response.readline().decode("utf8")
    _version, status, _explanation = status_line.split(" ", 2)
    status = int(status)
    response_headers: Headers = {}
    while True:
        line = response.readline().decode("utf8")
        if line == "\r\n":
            break
        key, value = line.split(":", 1)
        response_headers[key.casefold()] = value.strip()

    # 处理分块body
    if response_headers.get("transfer-encoding") == "chunked":
        chunks: list[bytes] = []
        while True:
            size = response.readline().decode("utf8").strip()
            chunk_size = int(size.split(";", 1)[0], 16)
            if chunk_size == 0:
                while response.readline() != b"\r\n":
                    pass
                break
            chunks.append(response.read(chunk_size))
            _ = response.readline()
        response_body = b"".join(chunks)
    else:
        response_body = response.read(int(response_headers.get("content-length", 0)))

    return HttpResponse(status=status, headers=response_headers, body=response_body)


def decode_body(response: HttpResponse) -> str:
    # 处理压缩body
    raw = response.body
    if response.headers.get("content-encoding") == "gzip":
        raw = gzip.decompress(raw)
    return raw.decode("utf8")


def fetch_http(target: HttpTarget) -> tuple[HttpResponse, str]:
    s = get_socket(target)
    send_request(s, target)
    response = read_response(s)
    return response, decode_body(response)
