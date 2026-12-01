from dataclasses import dataclass
from tkinter.font import Font
from typing import NamedTuple


@dataclass(frozen=True)
class Text:
    text: str


@dataclass(frozen=True)
class Tag:
    tag: str


type Token = Text | Tag


class LineItem(NamedTuple):
    cursor_x: int
    word: str
    font: Font
    is_sup: bool
