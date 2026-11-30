import sys
import tkinter
from typing import final

from .url import URL

WIDTH, HEIGHT = 800, 600
HSTEP, VSTEP = 13, 18
SCROLL_STEP = 100

type Display_List = list[tuple[int, int, str]]


@final
class Browser:
    __slots__ = ("canvas", "display_list", "scroll", "window")
    window: tkinter.Tk
    canvas: tkinter.Canvas
    display_list: Display_List
    scroll: float

    def __init__(self):
        self.window = tkinter.Tk()
        self.canvas = tkinter.Canvas(self.window, width=WIDTH, height=HEIGHT)
        self.display_list = []
        self.scroll = 0

        _ = self.window.bind("<Down>", lambda _e: self.scroll_by(SCROLL_STEP))
        _ = self.window.bind("<Up>", lambda _e: self.scroll_by(-SCROLL_STEP))
        _ = self.window.bind(
            "<MouseWheel>",
            lambda e: self.scroll_by(
                -e.delta * 10 if sys.platform == "darwin" else -e.delta / 12
            ),
        )
        _ = self.window.bind("<Button-4>", lambda _e: self.scroll_by(-10))
        _ = self.window.bind("<Button-5>", lambda _e: self.scroll_by(10))
        self.canvas.pack()

    def load(self, url: URL) -> None:
        body = url.request()
        text = self.lex(body, url.view_source_flag)
        self.display_list = layout(text)
        self.draw()

    def lex(self, body: str, viewSource: bool) -> str:
        if viewSource:
            return body
        text = ""
        in_tag = False
        i = 0
        while i < len(body):
            if body[i] == "<":
                in_tag = True
                i += 1
            elif body[i] == ">":
                in_tag = False
                i += 1
            elif not in_tag:
                if body.startswith("&lt;", i):
                    text += "<"
                    i += 4
                elif body.startswith("&gt;", i):
                    text += ">"
                    i += 4
                else:
                    text += body[i]
                    i += 1
            else:
                i += 1
        return text

    def draw(self):
        self.canvas.delete("all")
        for x, y, c in self.display_list:
            if y > self.scroll + HEIGHT:
                continue
            if y + VSTEP < self.scroll:
                continue
            _ = self.canvas.create_text(x, y - self.scroll, text=c)

    def scroll_by(self, delta: float):
        self.scroll = max(0, self.scroll + delta)
        self.draw()


def layout(text: str) -> list[tuple[int, int, str]]:
    display_list: list[tuple[int, int, str]] = []
    cursor_x, cursor_y = HSTEP, VSTEP
    i = 0
    while i < len(text):
        if text.startswith("\r\n", i):
            cursor_x = HSTEP
            cursor_y += VSTEP * 2
            i += 2
            continue
        elif text.startswith("\n", i):
            cursor_x = HSTEP
            cursor_y += VSTEP * 2
            i += 1
            continue
        elif cursor_x >= WIDTH - HSTEP:
            cursor_x = HSTEP
            cursor_y += VSTEP
        display_list.append((cursor_x, cursor_y, text[i]))
        cursor_x += HSTEP
        i += 1
    return display_list
