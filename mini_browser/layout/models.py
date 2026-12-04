import tkinter
from tkinter.font import Font
from typing import NamedTuple, final


class LineItem(NamedTuple):
    cursor_x: int
    word: str
    font: Font
    color: str


@final
class DrawText:
    __slots__ = ("bottom", "color", "font", "left", "text", "top")

    top: int
    left: int
    bottom: int
    text: str
    font: Font
    color: str

    def __init__(self, x1: int, y1: int, text: str, font: Font, color: str):
        self.top = y1
        self.left = x1
        self.bottom = y1 + font.metrics("linespace")

        self.text = text
        self.font = font
        self.color = color

    def execute(self, scroll: int, canvas: tkinter.Canvas):
        _ = canvas.create_text(
            self.left,
            self.top - scroll,
            text=self.text,
            font=self.font,
            fill=self.color,
            anchor="nw",
        )


@final
class DrawRect:
    __slots__ = ("bottom", "color", "left", "right", "top")

    top: int
    bottom: int
    left: int
    right: int
    color: str

    def __init__(self, x1: int, y1: int, x2: int, y2: int, color: str):
        self.left = x1
        self.top = y1
        self.right = x2
        self.bottom = y2
        self.color = color

    def execute(self, scroll: int, canvas: tkinter.Canvas):
        _ = canvas.create_rectangle(
            self.left,
            self.top - scroll,
            self.right,
            self.bottom - scroll,
            width=0,
            fill=self.color,
        )
