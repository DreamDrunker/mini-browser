import io
import unittest
from unittest.mock import patch

from mini_browser import URL
from mini_browser.browser import load


class TestURL(unittest.TestCase):
    def test_parse_http_url(self) -> None:
        url = URL("http://example.org/index.html")
        self.assertEqual(url.scheme, "http")
        self.assertEqual(url.host, "example.org")
        self.assertEqual(url.path, "/index.html")

    def test_parse_data_url(self) -> None:
        url = URL("data:text/html,Hello world!")
        self.assertEqual(url.scheme, "data")
        self.assertEqual(url.mediaType, "text/html")
        self.assertEqual(url.data, "Hello world!")
        self.assertEqual(url.request(), "Hello world!")

    def test_data_url_with_colon_and_comma(self) -> None:
        url = URL("data:text/html,<p>a:b,c</p>")
        self.assertEqual(url.scheme, "data")
        self.assertEqual(url.mediaType, "text/html")
        self.assertEqual(url.request(), "<p>a:b,c</p>")

    def test_load_data_url(self) -> None:
        with patch("sys.stdout", new_callable=io.StringIO) as stdout:
            load(URL("data:text/html,<p>Hello world!</p>"))
        self.assertEqual(stdout.getvalue(), "Hello world!")


if __name__ == "__main__":
    unittest.main()
