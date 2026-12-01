from tkinter import Label
from tkinter.font import Font
from typing import Literal

type FontWeight = Literal["normal", "bold"]
type FontStyle = Literal["roman", "italic"]
type FontKey = tuple[int, FontWeight, FontStyle]

FONTS: dict[FontKey, tuple[Font, Label]] = {}


def get_font(size: int, weight: FontWeight, style: FontStyle) -> Font:
    key: FontKey = (size, weight, style)
    if key not in FONTS:
        font = Font(size=size, weight=weight, slant=style)
        label = Label(font=font)
        FONTS[key] = (font, label)
    return FONTS[key][0]
