"""Read grammatical roles from pre-existing blanks before seeing their names."""

import re
import sys
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "148-repetition"))
import pairs148 as p

DECL = re.compile(r"(?<![A-Z])\(E?□(\d+)\)")
PREVIOUS = re.compile(r"(?<![A-Z])\(E?(?:□\d+|[A-Z])\)$")
PREDICATE = re.compile(r"\(?(?P<name>(?:\\fr)?[A-Z])\(□(\d+)\)")
RELATION = re.compile(r"\(□(\d+)[=<>](?:□(\d+)|\d+)\)")


def links(text):
    """Return blank numbers, never assuming successive blanks share a name."""
    if text.count("$") % 2:
        raise ValueError("unbalanced math delimiters")
    for part in text.split("$")[1::2]:
        s = re.sub(r"\s+", "", part)
        for decl in DECL.finditer(s):
            if PREVIOUS.search(s[: decl.start()]):
                continue
            i = int(decl[1])
            app = PREDICATE.match(s, decl.end())
            if app:
                yield "unary", i, int(app[2])
                tail = re.match(
                    r"\\seq" + re.escape(app["name"]) + r"\(□(\d+)\)", s[app.end() :]
                )
                if tail:
                    yield "across", i, int(tail[1])
            rel = RELATION.match(s, decl.end())
            if rel:
                yield "left", i, int(rel[1])
                if rel[2]:
                    yield "right", i, int(rel[2])


class Pair(NamedTuple):
    row: str
    role: str
    first: int
    second: int
    a: int | None
    b: int | None

    def located(self):
        return self.a is not None and self.b is not None


def addresses(data):
    by_position = {(s.page, s.x, s.y): i for i, s in enumerate(data.sites)}
    out = {}
    for page, groups in p.r.locations.h.prev.sites().items():
        for tag, line, _ in groups:
            for n, _, _, point in line:
                j = by_position.get((page, *point[:2]))
                if j is not None:
                    if (tag, n) in out or n != data.blanks[j]:
                        raise ValueError("ambiguous blank")
                    out[tag, n] = j
    if sorted(out.values()) != list(range(len(data.sites))):
        raise ValueError("missing or repeated site")
    return out


def inventory(data):
    slots = addresses(data)
    tags = {tag for tag, _ in slots}
    rows = {}
    for f in sorted(p.r.locations.LOC.glob("*/rows.md")):
        for part in f.read_text().split("## ")[1:]:
            tag = part.splitlines()[0]
            if tag not in tags:
                continue
            if tag in rows:
                raise ValueError("duplicate row")
            (rows[tag],) = re.findall(r"^    (.*□.*)", part, re.MULTILINE)
    if set(rows) != tags or len(rows) != 57:
        raise ValueError("row inventory changed")
    allowed = {tuple(pair) for pairs in data.pairs for pair in pairs}
    for tag, s in sorted(rows.items()):
        for role, i, j in links(s):
            x = Pair(tag, role, i, j, slots.get((tag, i)), slots.get((tag, j)))
            if x.located() and (x.a, x.b) not in allowed:
                raise ValueError("not a pair from 148")
            yield x


def requested():
    base = p.r.HERE.parents[2] / "annotations/letter_check"
    return {
        (tag, int(n))
        for f in base.glob("*/uses.tsv")
        for text in f.read_text().splitlines()
        for tag, n, role in [text.split()]
        if role == "asked"
    }


def inspect(pairs, y):
    questions = requested()
    print("role row blank indices, site IDs, names, previously asked endpoints")
    for x in pairs:
        a, b = (y[i] if i is not None else "-" for i in (x.a, x.b))
        asked = [n for n in (x.first, x.second) if (x.row, n) in questions]
        print(x.role, x.row, x.first, x.second, x.a, x.b, a, b, asked)


if __name__ == "__main__":
    data, y = p.inventory()
    inspect(list(inventory(data)), y)
