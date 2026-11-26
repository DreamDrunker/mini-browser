import sys

from .browser import load
from .url import URL


def main() -> None:
    load(URL(sys.argv[1]))


if __name__ == "__main__":
    main()
