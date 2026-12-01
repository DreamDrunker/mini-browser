from dataclasses import dataclass


@dataclass(frozen=True)
class Text:
    text: str


@dataclass(frozen=True)
class Tag:
    tag: str


type Token = Text | Tag
