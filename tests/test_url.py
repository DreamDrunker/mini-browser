import io
import unittest
from unittest.mock import patch

from mini_browser import URL
from mini_browser.browser import load, show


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
        self.assertFalse(normal_url.viewSource)

        source_url = URL("view-source:http://example.org/index.html")
        self.assertTrue(source_url.viewSource)
        self.assertEqual(source_url.scheme, "http")
        self.assertEqual(source_url.host, "example.org")
        self.assertEqual(source_url.path, "/index.html")

    def test_load_view_source_data_url(self) -> None:
        with patch("sys.stdout", new_callable=io.StringIO) as stdout:
            load(URL("view-source:data:text/html,<div>&lt;hi&gt;</div>"))
        self.assertEqual(stdout.getvalue(), "<div>&lt;hi&gt;</div>")


if __name__ == "__main__":
    unittest.main()
