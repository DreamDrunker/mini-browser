import argparse
import tkinter

from mini_browser.browser import Browser, Direction

from .url import URL


def main() -> None:
    parser = argparse.ArgumentParser()
    _ = parser.add_argument(
        "url",
        nargs="?",
        default="file://~/Developer/mini-browser/test.html",
    )
    _ = parser.add_argument(
        "--direction",
        choices=("left", "right"),
        default="left",
    )
    args = parser.parse_args()

    direction: Direction = "right" if args.direction == "right" else "left"
    Browser(direction=direction).load(URL(args.url))
    tkinter.mainloop()


if __name__ == "__main__":
    main()
