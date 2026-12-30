"""Select complete quantified spans without inspecting the names."""

import re
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "150-renamings"))
import find150 as f

PREFIX = re.compile(r"^(?:\(E?□\))+")
PRED = r"(?:[A-Z<]|\\(?:mathfrak\{[A-Z]\}|fr[A-Z]|alpha|Phi))"
ATOM = PRED + r"\(□(?:,□)*\)"
SINGLE = re.compile("(?:" + ATOM + r"|\\overline\{" + ATOM + r"\})")


def arity(shape):
    prefix = PREFIX.match(shape)
    if not prefix:
        return 0
    k = prefix.group().count("□")
    body = shape[prefix.end() :]
    if k not in (2, 3) or body.count("□") < k:
        return 0
    if SINGLE.fullmatch(body):
        return k
    if not (body.startswith("(") and body.endswith(")")):
        return 0
    depth = 0
    for c in body[1:-1]:
        depth += (c == "(") - (c == ")")
        if depth < 0:
            return 0
    # A unary predicate's argument parentheses do not start a binder.
    stripped = re.sub(ATOM, "P", body)
    if depth or re.search(r"\(E?□\)|[A-Z}]□|\d|\\dots|_", stripped):
        return 0
    return k


@dataclass(frozen=True)
class Case:
    addr: str
    page: int
    row: int
    layer: str
    shape: str
    k: int
    photo: str

    @property
    def n(self):
        return self.shape.count("□")


def material():
    photos = f.pages()
    banned = {photos[p] for p in (62, 94)}
    forms, _, _, names = f.prepare(
        f.rows([p for p, v in photos.items() if v not in banned])
    )
    cases = []
    keys = {}
    for a in forms:
        k = arity(a.shape)
        if k:
            p = a.address.page
            label = str(a.address)
            cases.append(Case(label, p, a.address.row, a.layer, a.shape, k, photos[p]))
            keys[label] = names[a.address]
    return cases, keys


def manifest(cases):
    return "".join(
        f"{c.addr}\t{c.layer}\t{c.photo}\t{c.k}\t{c.n}\t{c.shape}\n" for c in cases
    )


if __name__ == "__main__":
    print(manifest(material()[0]), end="")
