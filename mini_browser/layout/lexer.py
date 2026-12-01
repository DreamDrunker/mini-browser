from mini_browser.layout.models import Tag, Text, Token


# 状态机：
# state: in_tag/not in_tag
# in_tag: 在标签中，buffer内为tag
# not in_tag: 正文，buffer内为text
# 当遇到<，说明正文结束，buffer进入out，进入in_tag
# 当遇到>，说明标签结束，buffer进入out，进入not in_tag
def lex(body: str, view_source: bool) -> list[Token]:
    if view_source:
        return [Text(body)]
    out: list[Token] = []
    buffer = ""
    in_tag = False

    for c in body:
        if c == "<":
            if buffer:
                out.append(
                    Text(
                        buffer.replace("&lt;", "<")
                        .replace("&gt;", ">")
                        .replace("&shy;", "\N{SOFT HYPHEN}")
                    )
                )
                buffer = ""
            in_tag = True
        elif c == ">":
            if buffer:
                out.append(Tag(buffer))
                buffer = ""
            in_tag = False
        else:
            buffer += c
    if not in_tag and buffer:
        out.append(
            Text(
                buffer.replace("&lt;", "<")
                .replace("&gt;", ">")
                .replace("&shy;", "\N{SOFT HYPHEN}")
            )
        )
    return out
