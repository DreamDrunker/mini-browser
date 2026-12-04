import re
from typing import final

from mini_browser.html_parser.models import Element, Text

VOID_TAGS = frozenset(
    {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
    }
)

HEAD_TAGS = frozenset(
    {
        "base",
        "basefont",
        "bgsound",
        "noscript",
        "link",
        "meta",
        "title",
        "style",
        "script",
    }
)


@final
class HtmlParser:
    __slots__ = ("body", "unfinished")
    unfinished: list[Element]
    body: str

    def __init__(self, body: str):
        self.unfinished = []
        self.body = body

    def parse(self, view_source: bool):
        if view_source:
            pre = Element(tag="pre", attributes={}, parent=None)
            pre.children.append(Text(text=self.body, parent=pre))
            return pre
        buffer = ""
        in_tag = False
        i = 0
        while i < len(self.body):
            if not in_tag and self.unfinished and self.unfinished[-1].tag == "script":
                end = self.body.casefold().find("</script>", i)
                if end == -1:
                    self.add_text(self.body[i:])
                    break
                if end > i:
                    self.add_text(self.body[i:end])
                self.add_tag("/script")
                i = end + len("</script>")
                continue

            if self.body.startswith("<!--", i) and not in_tag:
                if buffer:
                    self.add_text(buffer)
                    buffer = ""
                i += 4
                end = self.body.find("-->", i)
                if end == -1:
                    break
                i = end + 3
                continue
            if self.body[i] == "<":
                if buffer:
                    self.add_text(buffer)
                    buffer = ""
                in_tag = True
            elif self.body[i] == ">":
                if buffer:
                    self.add_tag(buffer)
                    buffer = ""
                in_tag = False
            else:
                buffer += self.body[i]
            i += 1
        if not in_tag and buffer:
            self.add_text(buffer)
        return self.finish()

    def add_text(self, text: str):
        if text.isspace():
            return
        self.ensure_implicit_tags(None)
        if self.unfinished:
            parent = self.unfinished[-1]
            parent.children.append(
                Text(
                    text=text.replace("&lt;", "<")
                    .replace("&gt;", ">")
                    .replace("&shy;", "\N{SOFT HYPHEN}"),
                    parent=parent,
                )
            )

    def add_tag(self, raw_tag: str):
        if raw_tag.startswith("!"):
            return
        if raw_tag.startswith("/"):
            if len(self.unfinished) > 1:
                _ = self.unfinished.pop()
            return
        tag, attributes = parse_tag(raw_str=raw_tag)
        self.ensure_implicit_tags(tag)
        if tag == "p":
            while any(el.tag == "p" for el in self.unfinished):
                el = self.unfinished.pop()
        if tag == "li":
            for i in range(len(self.unfinished)):
                el = self.unfinished[-1 - i]
                if el.tag == "ul" or el.tag == "ol":
                    break
                elif el.tag == "li":
                    self.unfinished = self.unfinished[: -1 - i]
                    break
        parent = self.unfinished[-1] if self.unfinished else None
        element = Element(tag=tag, parent=parent, attributes=attributes)
        if tag in VOID_TAGS:
            if parent is not None:
                parent.children.append(element)
            return
        if parent is not None:
            parent.children.append(element)
        self.unfinished.append(element)

    def finish(self):
        if not self.unfinished:
            self.unfinished.append(Element(tag="html", parent=None, attributes={}))
        return self.unfinished[0]

    def ensure_implicit_tags(self, tag: str | None):
        while True:
            open_tags = [el.tag for el in self.unfinished]
            if open_tags == [] and tag != "html":
                self.add_tag("html")
            elif open_tags == ["html"] and tag not in ("head", "body", "/html"):
                if tag in HEAD_TAGS:
                    self.add_tag("head")
                else:
                    self.add_tag("body")
            elif (
                open_tags == ["html", "head"]
                and tag != "/head"
                and tag not in HEAD_TAGS
            ):
                self.add_tag("/head")
            else:
                break


def parse_tag(raw_str: str) -> tuple[str, dict[str, str]]:
    parts: list[str] = re.findall(r"""(?:[^\s"']|"[^"]*"|'[^']*')+""", raw_str)
    tag = parts.pop(0).casefold()
    attributes: dict[str, str] = {}
    for part in parts:
        if "=" in part:
            key, value = part.split("=", 1)
            if len(value) >= 2 and (value[0] in ("'", '"')):
                value = value[1:-1]
            attributes[key.casefold()] = value
        else:
            attributes[part.casefold()] = ""
    return tag, attributes
