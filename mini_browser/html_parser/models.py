from __future__ import annotations

from dataclasses import dataclass, field

type Node = Text | Element


@dataclass
class Text:
    text: str
    parent: Element | None
    children: list[Node] = field(default_factory=list)

    def __repr__(self) -> str:
        return repr(self.text)


@dataclass
class Element:
    tag: str
    attributes: dict[str, str]
    parent: Element | None
    children: list[Node] = field(default_factory=list)

    def __repr__(self) -> str:
        return f"<{self.tag}>"
