import itertools
from tkinter.font import Font
from typing import Literal, final

from mini_browser.html_parser import Element, Node, Text
from mini_browser.layout.font import FontStyle, FontWeight, get_font
from mini_browser.layout.models import LineItem

type Line = list[LineItem]
type Display_List = list[tuple[int, int, str, Font]]

type Direction = Literal["left", "right"]

WIDTH, HEIGHT = 800, 600
HSTEP, VSTEP = 13, 18


@final
class Layout:
    __slots__ = (
        "abbr",
        "centered",
        "cursor_x",
        "cursor_y",
        "direction",
        "display_list",
        "line",
        "pre",
        "size",
        "style",
        "sup",
        "tree",
        "weight",
        "width",
    )
    display_list: Display_List
    line: Line
    tree: Node
    cursor_x: int
    cursor_y: int

    size: int
    weight: FontWeight
    style: FontStyle
    centered: bool
    sup: bool
    abbr: bool
    pre: bool

    width: int

    def __init__(self, tree: Node, width: int = WIDTH, direction: Direction = "left"):
        self.display_list = []
        self.line = []
        self.tree = tree
        self.cursor_x = HSTEP
        self.cursor_y = VSTEP

        self.size = 16
        self.weight = "normal"
        self.style = "roman"
        self.centered = False
        self.sup = False
        self.abbr = False
        self.pre = False

        self.width = width
        self.direction = direction

        self.recurse(tree)
        self.flush()

    def recurse(self, tree: Node):
        match tree:
            case Text(text=text):
                if self.pre:
                    self.pre_text(text)
                else:
                    for word in text.split():
                        self.word(word)
            case Element(tag=tag, children=children):
                if tag in ("head", "script", "style"):
                    return
                self.open_tag(tree)
                for child in children:
                    self.recurse(child)
                self.close_tag(tree)

    def open_tag(self, node: Element):
        if node.tag == "b":
            self.weight = "bold"
        elif node.tag == "i":
            self.style = "italic"
        elif node.tag == "small":
            self.size -= 2
        elif node.tag == "big":
            self.size += 4
        elif node.tag == "br":
            self.flush()
        elif node.tag == "h1" and node.attributes.get("class") == "title":
            self.flush()
            self.centered = True
        elif node.tag == "sup":
            self.sup = True
        elif node.tag == "abbr":
            self.abbr = True
        elif node.tag == "pre":
            self.flush()
            self.pre = True

    def close_tag(self, node: Element):
        if node.tag == "b":
            self.weight = "normal"
        elif node.tag == "i":
            self.style = "roman"
        elif node.tag == "small":
            self.size += 2
        elif node.tag == "big":
            self.size -= 4
        elif node.tag == "p":
            self.flush()
            self.cursor_y += VSTEP
        elif node.tag == "h1" and node.attributes.get("class") == "title":
            self.flush()
            self.centered = False
        elif node.tag == "sup":
            self.sup = False
        elif node.tag == "abbr":
            self.abbr = False
        elif node.tag == "pre":
            self.flush()
            self.pre = False

    def word(self, word: str):
        base_size = self.size if not self.sup else self.size // 2
        font = get_font(size=base_size, weight=self.weight, style=self.style)
        small_bold_font = (
            get_font(size=int(base_size * 0.75), weight="bold", style=self.style)
            if self.abbr
            else font
        )
        parts = word.split("\N{SOFT HYPHEN}")
        chunk = ""
        for i, part in enumerate(parts):
            is_last = i == len(parts) - 1
            candidate = chunk + part
            suffix = "" if is_last else "-"
            candidate_width = sum(
                seg_font.measure(seg)
                for seg, seg_font in to_segments(
                    candidate + suffix, font, small_bold_font, self.abbr
                )
            )
            # 本行可以放下
            if self.cursor_x + candidate_width <= self.width - HSTEP:
                chunk = candidate
            # 本行放不下，单词可以被部分分割
            elif chunk:
                # 可在本行放下的存入本行
                for seg, seg_font in to_segments(
                    chunk + "-", font, small_bold_font, self.abbr
                ):
                    self.line.append(
                        LineItem(
                            cursor_x=self.cursor_x,
                            word=seg,
                            font=seg_font,
                            is_sup=self.sup,
                        )
                    )
                    self.cursor_x += seg_font.measure(seg)
                self.flush()
                chunk = part
            # 本行放不下，且单词无法被分割了，应该直接进入下一行（本行有内容）
            elif self.line:
                self.flush()
                chunk = part
            # 本行放不下，单词也无法被分割，但本行无内容，因此无论如何必须直接渲染
            else:
                chunk = part
        for seg, seg_font in to_segments(chunk, font, small_bold_font, self.abbr):
            self.line.append(
                LineItem(
                    cursor_x=self.cursor_x, word=seg, font=seg_font, is_sup=self.sup
                )
            )
            self.cursor_x += seg_font.measure(seg)
        self.cursor_x += font.measure(" ")

    def pre_text(self, text: str):
        base_size = self.size if not self.sup else self.size // 2
        font = get_font(base_size, self.weight, self.style, "Courier New")
        segments = text.replace("\r\n", "\n").split("\n")
        for i, seg_text in enumerate(segments):
            if i > 0:
                if self.line:
                    self.flush()
                else:
                    self.cursor_y += int(1.25 * font.metrics("linespace"))
            if seg_text:
                self.line.append(
                    LineItem(
                        cursor_x=self.cursor_x,
                        word=seg_text,
                        font=font,
                        is_sup=self.sup,
                    )
                )
            self.cursor_x += font.measure(seg_text)

    def flush(self):
        if not self.line:
            return
        metrics = [lineitem.font.metrics() for lineitem in self.line]
        max_ascent = max(metric["ascent"] for metric in metrics)
        baseline = int(self.cursor_y + 1.25 * max_ascent)
        line_end = self.line[-1].cursor_x + self.line[-1].font.measure(
            self.line[-1].word
        )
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


def to_segments(text: str, normal_font: Font, small_font: Font, is_abbr: bool):
    if not is_abbr:
        return [(text, normal_font)]
    return [
        ("".join(chars).upper(), small_font)
        if is_lower
        else ("".join(chars), normal_font)
        for is_lower, chars in itertools.groupby(text, str.islower)
    ]
