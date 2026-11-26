import unittest

from mini_browser import URL


class TestURL(unittest.TestCase):
    @unittest.skip("Enable after implementing URL.__init__ in Chapter 1")
    def test_parse_http_url(self) -> None:
        url = URL("http://example.org/index.html")
        self.assertEqual(url.scheme, "http")
        self.assertEqual(url.host, "example.org")
        self.assertEqual(url.path, "/index.html")


if __name__ == "__main__":
    unittest.main()
