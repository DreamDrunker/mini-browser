import sys
import tkinter

from mini_browser.browser import Browser

from .url import URL


def main() -> None:
    if len(sys.argv) > 1:
        address = sys.argv[1]
    else:
        address = "file://~/Developer/mini-browser/test.html"
    Browser().load(URL(address))
    tkinter.mainloop()


if __name__ == "__main__":
    main()
