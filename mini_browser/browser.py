import sys
import tkinter
from pathlib import Path
from typing import Literal, final

from .url import URL

WIDTH, HEIGHT = 800, 600
HSTEP, VSTEP = 13, 18
SCROLL_STEP = 100
SCROLLBAR_WIDTH = 10
EMOJI_DIR = Path(__file__).resolve().parent / "openmoji"

type Direction = Literal["left", "right"]
type Display_List = list[tuple[int, int, str]]


@final
class Browser:
    __slots__ = (
        "canvas",
        "direction",
        "display_list",
        "emojis",
        "height",
        "scroll",
        "text",
        "width",
        "window",
    )
    window: tkinter.Tk
    canvas: tkinter.Canvas
    display_list: Display_List
    scroll: float
    width: int
    height: int
    text: str
    emojis: dict[str, tkinter.PhotoImage]
    direction: Direction

    def __init__(self, direction: Direction):
        self.window = tkinter.Tk()

        self.width = WIDTH
        self.height = HEIGHT
        self.text = ""
        self.emojis = {}
        self.direction = direction

        self.canvas = tkinter.Canvas(self.window, width=self.width, height=self.height)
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
        _ = self.canvas.bind("<Configure>", self.resize)
        self.canvas.pack(fill=tkinter.BOTH, expand=True)

    def load(self, url: URL) -> None:
        body = url.request()
        self.text = self.lex(body, url.view_source_flag)
        self.display_list = self.layout()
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

    def layout(self) -> list[tuple[int, int, str]]:
        line: list[str] = []
        display_list: list[tuple[int, int, str]] = []
        cursor_x, cursor_y = (
            HSTEP,
            VSTEP,
        )

        def flush_line():
            start_x = (
                HSTEP if self.direction == "left" else self.width - len(line) * HSTEP
            )
            for i, v in enumerate(line):
                display_list.append((start_x + i * HSTEP, cursor_y, v))
            line.clear()

        i = 0
        while i < len(self.text):
            if self.text.startswith("\r\n", i):
                flush_line()
                cursor_x = HSTEP
                cursor_y += VSTEP * 2
                i += 2
                continue
            elif self.text.startswith("\n", i):
                flush_line()
                cursor_x = HSTEP
                cursor_y += VSTEP * 2
                i += 1
                continue
            elif cursor_x >= self.width - HSTEP:
                flush_line()
                cursor_x = HSTEP
                cursor_y += VSTEP
            line.append(self.text[i])
            cursor_x += HSTEP
            i += 1

        flush_line()
        return display_list

    def draw(self):
        self.canvas.delete("all")
        for x, y, c in self.display_list:
            if y > self.scroll + self.height:
                continue
            if y + VSTEP < self.scroll:
                continue
            img = self.get_image(c)
            if img is not None:
                _ = self.canvas.create_image(x, y - self.scroll, image=img)
            else:
                _ = self.canvas.create_text(x, y - self.scroll, text=c)
        if not self.display_list:
            return
        content_height = self.display_list[-1][1] + VSTEP
        if content_height <= self.height:
            return

        scrollbar_x1 = (
            self.width - SCROLLBAR_WIDTH
            if self.direction == "left"
            else SCROLLBAR_WIDTH
        )
        scrollbar_y1 = self.scroll / content_height * self.height
        scrollbar_x2 = self.width if self.direction == "left" else 0
        scrollbar_y2 = (self.scroll + self.height) / content_height * self.height

        _ = self.canvas.create_rectangle(
            scrollbar_x1,
            scrollbar_y1,
            scrollbar_x2,
            scrollbar_y2,
            width=0,
            fill="blue",
        )

    def clamp_scroll(self):
        content_height = self.display_list[-1][1] + VSTEP if self.display_list else 0
        max_scroll = max(0, content_height - self.height)
        self.scroll = min(max_scroll, max(0, self.scroll))

    def scroll_by(self, delta: float):
        self.scroll += delta
        self.clamp_scroll()
        self.draw()

    def resize(self, e: tkinter.Event):
        if self.width == e.width and self.height == e.height:
            return
        self.width = e.width
        self.height = e.height
        self.display_list = self.layout()
        self.clamp_scroll()
        self.draw()

    def get_image(self, char: str) -> tkinter.PhotoImage | None:
        if char in self.emojis:
            return self.emojis[char]
        path = EMOJI_DIR / f"{ord(char):X}.png"
        if not path.is_file():
            return None
        img = tkinter.PhotoImage(file=str(path))
        self.emojis[char] = img
        return img
