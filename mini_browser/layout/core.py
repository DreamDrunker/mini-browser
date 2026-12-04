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
        "width",
        "x",
        "y",
    )
    node: Node
    parent: BlockLayout | DocumentLayout
    previous: BlockLayout | None
    children: list[BlockLayout]

    display_list: list[tuple[int, int, str, Font, str]]
    line: Line
    cursor_x: int
    cursor_y: int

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

    def recurse(self, node: Node):
        if isinstance(node, Text):
            for word in node.text.split():
                self.word(node, word)
            return
        if node.tag in ("head", "script", "style"):
            return
        if node.tag == "br":
            self.flush()
        for child in node.children:
            self.recurse(child)

    def word(self, node: Node, word: str):
        weight: FontWeight = "bold" if node.style["font-weight"] == "bold" else "normal"
        style: FontStyle = "italic" if node.style["font-style"] == "italic" else "roman"
        size: int = int(float(node.style["font-size"][:-2]) * 0.75)
        font = get_font(size=size, weight=weight, style=style)
        w = font.measure(word)
        if self.cursor_x + w > self.width:
            self.flush()
        color = node.style["color"]
        self.line.append(
            LineItem(cursor_x=self.cursor_x, word=word, font=font, color=color)
        )
        self.cursor_x += w + font.measure(" ")

    def flush(self):
        if not self.line:
            return
        metrics = [item.font.metrics() for item in self.line]
        max_ascent = max(metric["ascent"] for metric in metrics)
        baseline = int(self.cursor_y + 1.25 * max_ascent)
        for rel_x, word, font, color in self.line:
            x = self.x + rel_x
            y = self.y + baseline - font.metrics("ascent")
            self.display_list.append((x, y, word, font, color))
        self.cursor_x = 0
        max_descent = max(metric["descent"] for metric in metrics)
        self.cursor_y = int(baseline + 1.25 * max_descent)
        self.line.clear()

    def paint(self):
        cmds: list[DrawText | DrawRect] = []
        bgcolor = self.node.style.get("background-color", "transparent")
        if bgcolor != "transparent":
            x2, y2 = self.x + self.width, self.y + self.height
            rect = DrawRect(self.x, self.y, x2, y2, bgcolor)
            cmds.append(rect)
        if self.layout_mode() == "inline":
            for x, y, word, font, color in self.display_list:
                cmds.append(DrawText(x, y, word, font, color))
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
