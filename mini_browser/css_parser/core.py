from typing import final

from mini_browser.css_parser.models import (
    CSSRule,
    DescendantSelector,
    Selector,
    TagSelector,
)


@final
class CSSParser:
    __slots__ = ("pos", "source")
    source: str
    pos: int

    def __init__(self, source: str):
        self.source = source
        self.pos = 0

    def skip_whitespace(self):
        while self.pos < len(self.source) and self.source[self.pos].isspace():
            self.pos += 1

    def read_word(self) -> str:
        start = self.pos
        while self.pos < len(self.source):
            if self.source[self.pos].isalnum() or self.source[self.pos] in "#-.%":
                self.pos += 1
            else:
                break
        if self.pos == start:
            raise ValueError("Parsing error")
        return self.source[start : self.pos]

    def expect_char(self, ch: str):
        if self.pos >= len(self.source) or self.source[self.pos] != ch:
            raise ValueError("Parsing error")
        self.pos += 1

    def parse_pair(self) -> tuple[str, str]:
        prop = self.read_word().casefold()
        self.skip_whitespace()
        self.expect_char(":")
        self.skip_whitespace()
        val = self.read_word()
        return prop, val

    def skip_until(self, stop_chars: set[str]) -> str | None:
        while self.pos < len(self.source):
            if self.source[self.pos] in stop_chars:
                return self.source[self.pos]
            self.pos += 1
        return None

    def parse_declarations(self) -> dict[str, str]:
        pairs: dict[str, str] = {}
        while self.pos < len(self.source):
            try:
                self.skip_whitespace()
                prop, val = self.parse_pair()
                pairs[prop] = val
                self.skip_whitespace()
                self.expect_char(";")
            except ValueError:
                why = self.skip_until({";", "}"})
                if why == ";":
                    self.expect_char(";")
                    self.skip_whitespace()
                else:
                    break
        return pairs

    def parse_selector(self) -> Selector:
        out: Selector = TagSelector(self.read_word().casefold())
        self.skip_whitespace()
        while self.pos < len(self.source) and self.source[self.pos] != "{":
            tag = self.read_word().casefold()
            descendant = TagSelector(tag)
            out = DescendantSelector(out, descendant)
            self.skip_whitespace()
        return out

    def parse(self) -> list[CSSRule]:
        rules: list[CSSRule] = []
        while self.pos < len(self.source):
            try:
                self.skip_whitespace()
                selector = self.parse_selector()
                self.expect_char("{")
                self.skip_whitespace()
                body = self.parse_declarations()
                self.expect_char("}")
                rules.append((selector, body))
            except ValueError:
                why = self.skip_until({"}"})
                if why == "}":
                    self.expect_char("}")
                    self.skip_whitespace()
                else:
                    break
        return rules
