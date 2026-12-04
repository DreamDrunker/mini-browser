from typing import final

from mini_browser.html_parser import Element, Node

type Selector = TagSelector | DescendantSelector
type CSSRule = tuple[Selector, dict[str, str]]


@final
class TagSelector:
    __slots__ = ("priority", "tag")
    tag: str
    priority: int

    def __init__(self, tag: str):
        self.tag = tag
        self.priority = 1

    def matches(self, node: Node) -> bool:
        return isinstance(node, Element) and self.tag == node.tag


@final
class DescendantSelector:
    __slots__ = ("ancestor", "descendant", "priority")
    ancestor: Selector
    descendant: Selector
    priority: int

    def __init__(self, ancestor: Selector, descendant: Selector):
        self.ancestor = ancestor
        self.descendant = descendant
        self.priority = ancestor.priority + descendant.priority

    def matches(self, node: Node) -> bool:
        if not self.descendant.matches(node):
            return False
        while node.parent:
            if self.ancestor.matches(node.parent):
                return True
            node = node.parent
        return False
