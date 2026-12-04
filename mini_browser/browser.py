from __future__ import annotations

import sys
import tkinter
from pathlib import Path
from typing import final

from mini_browser.css_parser import CSSParser, CSSRule, cascade_priority, style
from mini_browser.html_parser import Element, HtmlParser, Node
from mini_browser.layout.core import paint_tree

from .layout import Display_List, DocumentLayout
from .url import URL

WIDTH, HEIGHT = 800, 600
HSTEP, VSTEP = 13, 18
SCROLL_STEP = 100
SCROLLBAR_WIDTH = 10
EMOJI_DIR = Path(__file__).resolve().parent / "openmoji"

DEFAULT_STYLE_SHEET: list[CSSRule] = CSSParser(
    (Path(__file__).resolve().parent / "css_parser" / "browser.css").read_text(
        encoding="utf-8"
    )
).parse()


@final
class Browser:
    __slots__ = (
        "canvas",
        "display_list",
        "document",
        "emojis",
        "height",
        "nodes",
        "scroll",
        "width",
        "window",
    )
    window: tkinter.Tk
    document: DocumentLayout | None
    canvas: tkinter.Canvas
    display_list: Display_List
    scroll: int
    width: int
    height: int
    emojis: dict[str, tkinter.PhotoImage]
    nodes: Node | None

    def __init__(self):
        self.window = tkinter.Tk()
        self.document = None

        self.width = WIDTH
        self.height = HEIGHT
        self.emojis = {}
        self.nodes = None

        self.canvas = tkinter.Canvas(self.window, width=self.width, height=self.height)
        self.display_list = []
        self.scroll = 0

        _ = self.window.bind("<Down>", lambda _e: self.scroll_by(SCROLL_STEP))
        _ = self.window.bind("<Up>", lambda _e: self.scroll_by(-SCROLL_STEP))
        _ = self.window.bind(
            "<MouseWheel>",
            lambda e: self.scroll_by(
                -e.delta * 10 if sys.platform == "darwin" else -e.delta // 12
            ),
        )
        _ = self.window.bind("<Button-4>", lambda _e: self.scroll_by(-10))
        _ = self.window.bind("<Button-5>", lambda _e: self.scroll_by(10))
        _ = self.canvas.bind("<Configure>", self.resize)
        self.canvas.pack(fill=tkinter.BOTH, expand=True)

    def load(self, url: URL) -> None:
        body = url.request()
        self.nodes = HtmlParser(body).parse(url.view_source_flag)
        rules = DEFAULT_STYLE_SHEET.copy()
        links = [
            node.attributes["href"]
            for node in tree_to_list(self.nodes, [])
            if isinstance(node, Element)
            and node.tag == "link"
            and node.attributes.get("rel") == "stylesheet"
            and "href" in node.attributes
        ]
        for link in links:
            style_url = url.resolve(link)
            try:
                style_body = style_url.request()
            except Exception:
                continue
            rules.extend(CSSParser(style_body).parse())
        style(self.nodes, sorted(rules, key=cascade_priority))
        self.document = DocumentLayout(self.nodes, self.width)
        self.document.layout()
        self.display_list = []
        paint_tree(self.document, self.display_list)
        self.draw()

    def draw(self):
        self.canvas.delete("all")
        for cmd in self.display_list:
            if cmd.top > self.scroll + HEIGHT:
                continue
            if cmd.bottom < self.scroll:
                continue
            cmd.execute(self.scroll, self.canvas)

    def clamp_scroll(self):
        content_height = self.document.height if self.document else 0
        max_scroll = max(0, content_height - self.height)
        self.scroll = min(max_scroll, max(0, self.scroll))

    def scroll_by(self, delta: int):
        self.scroll += delta
        self.clamp_scroll()
        self.draw()

    def resize(self, e: tkinter.Event):
        if self.width == e.width and self.height == e.height:
            return
        self.width = e.width
        self.height = e.height
        if self.nodes is not None:
            self.document = DocumentLayout(self.nodes, self.width)
            self.document.layout()
            self.display_list = []
            paint_tree(self.document, self.display_list)
        self.clamp_scroll()
        self.draw()

    def get_image(self, char: str) -> tkinter.PhotoImage | None:
        if char in self.emojis:
            return self.emojis[char]
        if len(char) != 1:
            return None
        path = EMOJI_DIR / f"{ord(char):X}.png"
        if not path.is_file():
            return None
        img = tkinter.PhotoImage(file=str(path))
        self.emojis[char] = img
        return img


def tree_to_list(tree: Node, nodes: list[Node]) -> list[Node]:
    nodes.append(tree)
    for child in tree.children:
        tree_to_list(child, nodes)
    return nodes
