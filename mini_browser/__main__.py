import os
import sys

from .browser import load
from .url import URL


def main() -> None:
    if len(sys.argv) > 1:
        address = sys.argv[1]
    else:
        address = "file:///~/Developer/mini-browser/test.html"
    load(URL(address))


if __name__ == "__main__":
    main()
