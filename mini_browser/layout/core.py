from __future__ import annotations

from tkinter.font import Font
from typing import final

from mini_browser.html_parser import Element, Node, Text
from mini_browser.layout.font import FontStyle, FontWeight, get_font
from mini_browser.layout.models import DrawRect, DrawText, LineItem

type Line = list[LineItem]
type Display_List = list[DrawRect | DrawText]

WIDTH, HEIGHT = 800, 600
HSTEP, VSTEP = 13, 18
BLOCK_ELEMENTS = [
    "html",
    "body",
    "article",
    "section",
    "nav",
    "aside",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "hgroup",
    "header",
    "footer",
    "address",
    "p",
    "hr",
    "pre",
    "blockquote",
    "ol",
    "ul",
    "menu",
    "li",
    "dl",
    "dt",
    "dd",
    "figure",
    "figcaption",
    "main",
    "div",
    "table",
    "form",
    "fieldset",
    "legend",
    "details",
    "summary",
]

type Layout = BlockLayout | DocumentLayout


@final
class BlockLayout:
    __slots__ = (
        "children",
        "cursor_x",
        "cursor_y",
        "display_list",
        "height",
        "line",
        "node",
        "parent",
        "previous",
        "size",
        "style",
        "weight",
        "width",
        "x",
        "y",
    )
    node: Node
    parent: BlockLayout | DocumentLayout
    previous: BlockLayout | None
    children: list[BlockLayout]

    display_list: list[tuple[int, int, str, Font]]
    line: Line
    cursor_x: int
    cursor_y: int

    size: int
    weight: FontWeight
    style: FontStyle

    x: int
    y: int
    width: int
    height: int

    def __init__(
        self,
        node: Node,
        parent: BlockLayout | DocumentLayout,
        previous: BlockLayout | None,
        width: int = WIDTH,
    ):
        self.node = node
        self.parent = parent
        self.previous = previous
        self.children = []

        self.display_list = []
        self.line = []
        self.cursor_x = HSTEP
        self.cursor_y = VSTEP

        self.size = 16
        self.weight = "normal"
        self.style = "roman"

        self.x = 0
        self.y = 0
        self.width = 0
        self.height = 0

    def layout(self):
        self.x = self.parent.x
        self.y = (
            self.previous.y + self.previous.height if self.previous else self.parent.y
        )
        self.width = self.parent.width
        mode = self.layout_mode()
        if mode == "block":
            self.layout_intermediate()
        else:
            self.cursor_x = 0
            self.cursor_y = 0
            self.weight = "normal"
            self.style = "roman"
            self.size = 12
            self.line = []
            self.recurse(self.node)
            self.flush()
        for child in self.children:
            child.layout()
        self.height = (
            sum([child.height for child in self.children])
            if mode == "block"
            else self.cursor_y
        )

    def layout_mode(self):
        if isinstance(self.node, Text):
            return "inline"
        elif any(
            isinstance(child, Element) and child.tag in BLOCK_ELEMENTS
            for child in self.node.children
        ):
            return "block"
        elif self.node.children:
            return "inline"
        else:
            return "block"

    def layout_intermediate(self):
        previous = None
        for child in self.node.children:
            if isinstance(child, Element) and child.tag in ("head", "script", "style"):
                continue
            next = BlockLayout(child, self, previous)
            self.children.append(next)
            previous = next

    def recurse(self, tree: Node):
        match tree:
            case Text(text=text):
                for word in text.split():
                    self.word(word)
            case Element(tag=tag, children=children):
                if tag in ("head", "script", "style"):
                    return
                self.open_tag(tag)
                for child in children:
                    self.recurse(child)
                self.close_tag(tag)

    def open_tag(self, tag: str):
        if tag == "b":
            self.weight = "bold"
        elif tag == "i":
            self.style = "italic"
        elif tag == "small":
            self.size -= 2
        elif tag == "big":
            self.size += 4
        elif tag == "br":
            self.flush()

    def close_tag(self, tag: str):
        if tag == "b":
            self.weight = "normal"
        elif tag == "i":
            self.style = "roman"
        elif tag == "small":
            self.size += 2
        elif tag == "big":
            self.size -= 4
        elif tag == "p":
            self.flush()
            self.cursor_y += VSTEP

    def word(self, word: str):
        font = get_font(size=self.size, weight=self.weight, style=self.style)
        w = font.measure(word)
        if self.cursor_x + w > self.width:
            self.flush()
        self.line.append(LineItem(cursor_x=self.cursor_x, word=word, font=font))
        self.cursor_x += w + font.measure(" ")

    def flush(self):
        if not self.line:
            return
        metrics = [item.font.metrics() for item in self.line]
        max_ascent = max(metric["ascent"] for metric in metrics)
        baseline = int(self.cursor_y + 1.25 * max_ascent)
        for rel_x, word, font in self.line:
            x = self.x + rel_x
            y = self.y + baseline - font.metrics("ascent")
            self.display_list.append((x, y, word, font))
        self.cursor_x = 0
        max_descent = max(metric["descent"] for metric in metrics)
        self.cursor_y = int(baseline + 1.25 * max_descent)
        self.line.clear()

    def paint(self):
        cmds: list[DrawText | DrawRect] = []
        if isinstance(self.node, Element) and self.node.tag == "pre":
            x2, y2 = self.x + self.width, self.y + self.height
            rect = DrawRect(self.x, self.y, x2, y2, "gray")
            cmds.append(rect)
        if self.layout_mode() == "inline":
            for x, y, word, font in self.display_list:
                cmds.append(DrawText(x, y, word, font))
        return cmds


@final
class DocumentLayout:
    __slots__ = (
        "children",
        "height",
        "node",
        "parent",
        "width",
        "x",
        "y",
    )
    node: Node
    parent: None
    children: list[BlockLayout]

    x: int
    y: int
    width: int
    height: int

    def __init__(self, node: Node, width: int = WIDTH):
        self.node = node
        self.parent = None
        self.children = []
        self.width = width

        self.x = 0
        self.y = 0
        self.width = width - 2 * HSTEP
        self.height = 0

    def layout(self):
        child = BlockLayout(self.node, self, None, self.width)
        self.children.append(child)
        self.x = HSTEP
        self.y = VSTEP
        child.layout()
        self.height = child.height

    def paint(self) -> Display_List:
        return []


def paint_tree(layout_object: Layout, display_list: Display_List):
    display_list.extend(layout_object.paint())

    for child in layout_object.children:
        paint_tree(child, display_list)
