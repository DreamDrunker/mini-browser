from .url import URL


def show(body: str, viewSource: bool) -> None:
    if viewSource:
        print(body, end = "")
        return
    in_tag = False
    i = 0
    while i < len(body):
        if body[i] == "<":
            in_tag = True
            i += 1
        elif body[i] == ">":
            in_tag = False
            i += 1
        elif not in_tag:
            if body.startswith("&lt;", i):
                print("<", end = "")
                i += 4
            elif body.startswith("&gt;", i):
                print(">", end = "")
                i += 4
            else:
                print(body[i], end = "")
                i += 1
        else:
            i += 1


def load(url: URL) -> None:
    body = url.request()
    show(body, url.view_source_flag)
