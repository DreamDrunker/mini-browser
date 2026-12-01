from tkinter.font import Font
from typing import Literal, final

from mini_browser.layout.font import FontStyle, FontWeight, get_font
from mini_browser.layout.models import Tag, Text, Token

type Line = list[tuple[int, str, Font, bool]]
type Display_List = list[tuple[int, int, str, Font]]

type Direction = Literal["left", "right"]

WIDTH, HEIGHT = 800, 600
HSTEP, VSTEP = 13, 18


@final
class Layout:
    __slots__ = (
        "centered",
        "cursor_x",
        "cursor_y",
        "direction",
        "display_list",
        "line",
        "size",
        "style",
        "sup",
        "weight",
        "width",
    )
    display_list: Display_List
    line: Line
    cursor_x: int
    cursor_y: int

    size: int
    weight: FontWeight
    style: FontStyle
    centered: bool
    sup: bool

    width: int

    def __init__(
        self, tokens: list[Token], width: int = WIDTH, direction: Direction = "left"
    ):
        self.display_list = []
        self.line = []
        self.cursor_x = HSTEP
        self.cursor_y = VSTEP

        self.size = 16
        self.weight = "normal"
        self.style = "roman"
        self.centered = False
        self.sup = False

        self.width = width
        self.direction = direction

        for token in tokens:
            self.token(token)
        self.flush()

    def token(self, token: Token):
        match token:
            case Text(text=text):
                words = text.split()
                for word in words:
                    self.word(word)
            case Tag(tag=tag):
                if tag == "b":
                    self.weight = "bold"
                elif tag == "/b":
                    self.weight = "normal"
                elif tag == "i":
                    self.style = "italic"
                elif tag == "/i":
                    self.style = "roman"
                elif tag == "small":
                    self.size -= 2
                elif tag == "/small":
                    self.size += 2
                elif tag == "big":
                    self.size += 4
                elif tag == "/big":
                    self.size -= 4
                elif tag == "br":
                    self.flush()
                elif tag == "/p":
                    self.flush()
                    self.cursor_y += VSTEP
                elif tag == 'h1 class="title"':
                    self.flush()
                    self.centered = True
                elif tag == "/h1":
                    self.flush()
                    self.centered = False
                elif tag == "sup":
                    self.sup = True
                elif tag == "/sup":
                    self.sup = False

    def word(self, word: str):
        font = get_font(
            self.size if not self.sup else self.size // 2, self.weight, self.style
        )
        w = font.measure(word)
        if self.cursor_x + w > self.width - HSTEP:
            self.flush()
        self.line.append((self.cursor_x, word, font, self.sup))
        self.cursor_x += w + font.measure(" ")

    def flush(self):
        if not self.line:
            return
        metrics = [font.metrics() for _, _, font, _ in self.line]
        max_ascent = max(metric["ascent"] for metric in metrics)
        baseline = int(self.cursor_y + 1.25 * max_ascent)
        line_end = self.line[-1][0] + self.line[-1][2].measure(self.line[-1][1])
        remaining = self.width - line_end - HSTEP
        offset = 0 if self.direction == "left" else remaining
        if self.centered:
            offset = remaining // 2
        for cursor_x, word, font, sup in self.line:
            start_y = (
                baseline - font.metrics("ascent") if not sup else baseline - max_ascent
            )
            self.display_list.append((cursor_x + offset, start_y, word, font))
        self.cursor_x = HSTEP
        max_descent = max(metric["descent"] for metric in metrics)
        self.cursor_y = int(baseline + 1.25 * max_descent)
        self.line.clear()
