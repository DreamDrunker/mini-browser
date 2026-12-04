from mini_browser.css_parser.core import CSSParser
from mini_browser.css_parser.models import CSSRule
from mini_browser.html_parser import Element, Node

INHERITED_PROPERTIES: dict[str, str] = {
    "font-size": "16px",
    "font-style": "normal",
    "font-weight": "normal",
    "color": "black",
}


def cascade_priority(rule: CSSRule) -> int:
    selector, _ = rule
    return selector.priority


def style(node: Node, rules: list[CSSRule]) -> None:
    node.style = {}
    for prop, default_val in INHERITED_PROPERTIES.items():
        if node.parent:
            node.style[prop] = node.parent.style[prop]
        else:
            node.style[prop] = default_val
    for selector, body in rules:
        if not selector.matches(node):
            continue
        for prop, val in body.items():
            node.style[prop] = val
    if isinstance(node, Element) and "style" in node.attributes:
        pairs = CSSParser(node.attributes["style"]).parse_declarations()
        for prop, val in pairs.items():
            node.style[prop] = val

    if node.style["font-size"].endswith("%"):
        parent_font_size = (
            node.parent.style["font-size"]
            if node.parent
            else INHERITED_PROPERTIES["font-size"]
        )
        node_pct = float(node.style["font-size"][:-1]) / 100
        parent_px = float(parent_font_size[:-2])
        node.style["font-size"] = f"{node_pct * parent_px}px"

    for child in node.children:
        style(child, rules)
