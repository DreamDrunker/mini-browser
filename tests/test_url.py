import gzip
import io
import threading
import unittest
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Iterator
from unittest.mock import patch

from mini_browser import URL
from mini_browser.browser import load, show
from mini_browser.url.cache import CACHE
from mini_browser.url.http_client import SOCKET
from mini_browser.url.models import DataTarget, HttpTarget, ServerKey


class TestURL(unittest.TestCase):
    def test_parse_http_url(self) -> None:
        url = URL("http://example.org/index.html")
        self.assertEqual(
            url.target,
            HttpTarget(
                server=ServerKey(scheme="http", host="example.org", port=80),
                path="/index.html",
            ),
        )

    def test_parse_data_url(self) -> None:
        url = URL("data:text/html,Hello world!")
        self.assertEqual(
            url.target,
            DataTarget(media_type="text/html", data="Hello world!"),
        )
        self.assertEqual(url.request(), "Hello world!")

    def test_data_url_with_colon_and_comma(self) -> None:
        url = URL("data:text/html,<p>a:b,c</p>")
        self.assertEqual(
            url.target,
            DataTarget(media_type="text/html", data="<p>a:b,c</p>"),
        )
        self.assertEqual(url.request(), "<p>a:b,c</p>")

    def test_load_data_url(self) -> None:
        with patch("sys.stdout", new_callable=io.StringIO) as stdout:
            load(URL("data:text/html,<p>Hello world!</p>"))
        self.assertEqual(stdout.getvalue(), "Hello world!")

    def test_entities_in_show(self) -> None:
        cases = [
            ("&lt;div&gt;", "<div>"),
            ("<b>&lt;hello&gt;</b>", "<hello>"),
            ("1 &lt; 2 &amp; 3 &gt; 2", "1 < 2 &amp; 3 > 2"),
            ('<div title="&lt;">ok</div>', "ok"),
        ]
        for html, expected in cases:
            with self.subTest(html=html):
                with patch("sys.stdout", new_callable=io.StringIO) as stdout:
                    show(html, False)
                self.assertEqual(stdout.getvalue(), expected)

    def test_parse_view_source_url(self) -> None:
        normal_url = URL("http://example.org/index.html")
        self.assertFalse(normal_url.view_source_flag)

        source_url = URL("view-source:http://example.org/index.html")
        self.assertTrue(source_url.view_source_flag)
        self.assertEqual(
            source_url.target,
            HttpTarget(
                server=ServerKey(scheme="http", host="example.org", port=80),
                path="/index.html",
            ),
        )

    def test_load_view_source_data_url(self) -> None:
        with patch("sys.stdout", new_callable=io.StringIO) as stdout:
            load(URL("view-source:data:text/html,<div>&lt;hi&gt;</div>"))
        self.assertEqual(stdout.getvalue(), "<div>&lt;hi&gt;</div>")

    @contextmanager
    def _http_server(self, handler_cls: type[BaseHTTPRequestHandler]) -> Iterator[int]:
        server = HTTPServer(("127.0.0.1", 0), handler_cls)
        port = server.server_port
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield port
        finally:
            for key in list(SOCKET.keys()):
                if key.host == "127.0.0.1" and key.port == port:
                    SOCKET.pop(key).close()
            server.shutdown()
            server.server_close()

    def test_http_keep_alive_reuses_socket(self) -> None:
        client_addresses: list[tuple[str, int]] = []
        connection_headers: list[str | None] = []

        class KeepAliveHandler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def do_GET(self) -> None:
                client_addresses.append(self.client_address)
                connection_headers.append(self.headers.get("Connection"))
                body = f"body:{self.path}".encode("utf8")
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:
                pass

        with self._http_server(KeepAliveHandler) as port:
            server_key = ServerKey(scheme="http", host="127.0.0.1", port=port)
            first_body = URL(f"http://127.0.0.1:{port}/first").request()
            first_socket = SOCKET[server_key]
            second_body = URL(f"http://127.0.0.1:{port}/second").request()
            second_socket = SOCKET[server_key]

        self.assertEqual(first_body, "body:/first")
        self.assertEqual(second_body, "body:/second")
        self.assertIs(first_socket, second_socket)
        self.assertEqual(connection_headers, ["keep-alive", "keep-alive"])
        self.assertEqual(len(client_addresses), 2)
        self.assertEqual(client_addresses[0], client_addresses[1])

    def test_http_redirects(self) -> None:
        class RedirectHandler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def do_GET(self) -> None:
                if self.path == "/start":
                    body = b"Moved"
                    self.send_response(302)
                    self.send_header("Location", "/middle")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                elif self.path == "/middle":
                    port = self.server.server_port
                    self.send_response(301)
                    self.send_header("Location", f"http://127.0.0.1:{port}/final")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                elif self.path == "/final":
                    body = b"Final page"
                    self.send_response(200)
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:
                pass

        with self._http_server(RedirectHandler) as port:
            result = URL(f"http://127.0.0.1:{port}/start").request()

        self.assertEqual(result, "Final page")

    def test_http_redirect_loop_raises(self) -> None:
        class LoopHandler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def do_GET(self) -> None:
                self.send_response(302)
                self.send_header("Location", "/loop")
                self.send_header("Content-Length", "0")
                self.end_headers()

            def log_message(self, format: str, *args: object) -> None:
                pass

        with self._http_server(LoopHandler) as port:
            with self.assertRaises(RuntimeError):
                URL(f"http://127.0.0.1:{port}/loop").request()

    def test_http_caching_and_cache_control(self) -> None:
        counts = {"max_age": 0, "no_store": 0, "other": 0, "default": 0, "zero": 0}

        class CacheHandler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def do_GET(self) -> None:
                key = self.path.lstrip("/")
                counts[key] += 1
                body = f"{key}:{counts[key]}".encode("utf8")
                self.send_response(200)
                if key == "max_age":
                    self.send_header("Cache-Control", "max-age=60")
                elif key == "no_store":
                    self.send_header("Cache-Control", "no-store")
                elif key == "other":
                    self.send_header("Cache-Control", "private")
                elif key == "zero":
                    self.send_header("Cache-Control", "max-age=0")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:
                pass

        now = [1000.0]

        try:
            with patch("mini_browser.url.cache.time.time", side_effect=lambda: now[0]):
                with self._http_server(CacheHandler) as port:
                    self.assertEqual(URL(f"http://127.0.0.1:{port}/max_age").request(), "max_age:1")
                    now[0] = 1059.0
                    self.assertEqual(URL(f"http://127.0.0.1:{port}/max_age").request(), "max_age:1")
                    now[0] = 1060.0
                    self.assertEqual(URL(f"http://127.0.0.1:{port}/max_age").request(), "max_age:2")

                    self.assertEqual(URL(f"http://127.0.0.1:{port}/no_store").request(), "no_store:1")
                    self.assertEqual(URL(f"http://127.0.0.1:{port}/no_store").request(), "no_store:2")

                    self.assertEqual(URL(f"http://127.0.0.1:{port}/other").request(), "other:1")
                    self.assertEqual(URL(f"http://127.0.0.1:{port}/other").request(), "other:2")

                    self.assertEqual(URL(f"http://127.0.0.1:{port}/default").request(), "default:1")
                    self.assertEqual(URL(f"http://127.0.0.1:{port}/default").request(), "default:1")

                    self.assertEqual(URL(f"http://127.0.0.1:{port}/zero").request(), "zero:1")
                    self.assertEqual(URL(f"http://127.0.0.1:{port}/zero").request(), "zero:2")
        finally:
            CACHE.clear()

        self.assertEqual(counts, {"max_age": 2, "no_store": 2, "other": 2, "default": 1, "zero": 2})

    def test_http_compression_and_chunked(self) -> None:
        accept_encodings: list[str | None] = []

        def to_chunked(data: bytes) -> bytes:
            mid = len(data) // 2
            parts = [data[:mid], data[mid:]] if mid > 0 else [data]
            return b"".join(
                f"{len(part):x}\r\n".encode("utf8") + part + b"\r\n"
                for part in parts
                if part
            ) + b"0\r\n\r\n"

        class CompressionHandler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def do_GET(self) -> None:
                accept_encodings.append(self.headers.get("Accept-Encoding"))
                if self.path == "/gzip":
                    raw = gzip.compress(b"hello gzip!")
                    self.send_response(200)
                    self.send_header("Content-Encoding", "gzip")
                    self.send_header("Content-Length", str(len(raw)))
                    self.end_headers()
                    self.wfile.write(raw)
                elif self.path == "/chunked":
                    raw = to_chunked(b"hello chunked world!")
                    self.send_response(200)
                    self.send_header("Transfer-Encoding", "chunked")
                    self.end_headers()
                    self.wfile.write(raw)
                elif self.path == "/gzip_chunked":
                    raw = to_chunked(gzip.compress(b"hello gzip + chunked!"))
                    self.send_response(200)
                    self.send_header("Content-Encoding", "gzip")
                    self.send_header("Transfer-Encoding", "chunked")
                    self.end_headers()
                    self.wfile.write(raw)

            def log_message(self, format: str, *args: object) -> None:
                pass

        try:
            with self._http_server(CompressionHandler) as port:
                self.assertEqual(URL(f"http://127.0.0.1:{port}/gzip").request(), "hello gzip!")
                self.assertEqual(URL(f"http://127.0.0.1:{port}/chunked").request(), "hello chunked world!")
                self.assertEqual(URL(f"http://127.0.0.1:{port}/gzip_chunked").request(), "hello gzip + chunked!")
        finally:
            CACHE.clear()

        self.assertEqual(accept_encodings, ["gzip", "gzip", "gzip"])


if __name__ == "__main__":
    unittest.main()
