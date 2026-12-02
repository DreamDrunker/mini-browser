from tkinter.font import Font
from typing import NamedTuple


class LineItem(NamedTuple):
    cursor_x: int
    word: str
    font: Font
    is_sup: bool
