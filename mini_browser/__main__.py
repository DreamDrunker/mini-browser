import argparse
import tkinter

from mini_browser.browser import Browser

from .url import URL


def main() -> None:
    parser = argparse.ArgumentParser()
    _ = parser.add_argument(
        "url",
        nargs="?",
        default="file://~/Developer/mini-browser/test.html",
    )
    args = parser.parse_args()

    Browser().load(URL(args.url))
    tkinter.mainloop()


if __name__ == "__main__":
    main()
