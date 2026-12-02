from tkinter import Label
from tkinter.font import Font
from typing import Literal

type FontWeight = Literal["normal", "bold"]
type FontStyle = Literal["roman", "italic"]
type FontFamily = str | None
type FontKey = tuple[int, FontWeight, FontStyle, FontFamily]

FONTS: dict[FontKey, tuple[Font, Label]] = {}


def get_font(
    size: int, weight: FontWeight, style: FontStyle, family: str | None = None
) -> Font:
    key: FontKey = (size, weight, style, family)
    if key not in FONTS:
        font = (
            Font(size=size, weight=weight, slant=style, family=family)
            if family is not None
            else Font(size=size, weight=weight, slant=style)
        )
        label = Label(font=font)
        FONTS[key] = (font, label)
    return FONTS[key][0]
