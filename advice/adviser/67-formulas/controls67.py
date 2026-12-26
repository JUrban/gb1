"""Reconstruct public H41 / H44 controls and locate opportunities for exact copies."""

import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "66-repairs"))
from audit66 import RESERVED, sources
from inverse66 import ROOT, fnorm, sl, symbols

BASE = ROOT / "annotations/scholar_loop/ms2930"
PLANT = "ledger_control"
HIDE = "unread_ledger"
PLAIN = "unread_plain"


def records(file):
    for line in file.read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            yield line.split("\t")


def index(stage):
    out = {}
    for unit, names in records(BASE / stage / "index.tsv"):
        pages = tuple(int(t.removeprefix("page")) for t in names.split(", "))
        assert unit not in out and not RESERVED.intersection(pages)
        out[unit] = pages
    assert sum(map(len, out.values())) == len(set().union(*out.values()))
    return out


@dataclass(frozen=True)
class Item:
    unit: str
    page: int
    token: str
    original: str
    kind: str = ""
    damage: str = ""

    @property
    def address(self):
        r, n = self.token.removeprefix("r").split(".")
        return self.page, int(r), int(n)

    @property
    def label(self):
        return f"{self.unit}/p{self.page:03}/{self.token}"


def read():
    pool = list(sources())
    text = {a: t for a, _, t in pool}
    layer = {a: s for a, s, _ in pool}
    assert len(text) == len(pool) == 2180
    units = index(PLANT)
    pages = index(HIDE)
    assert pages == index(PLAIN)
    planted = [
        Item(u, int(p.removeprefix("p")), token, orig, kind, damage)
        for u in units
        for p, token, kind, orig, damage in records(BASE / PLANT / u / "PLANTED.tsv")
    ]
    hidden = [
        Item(u, int(p.removeprefix("p")), token, orig)
        for u, p, token, _, orig in records(BASE / HIDE / "HIDDEN.tsv")
    ]
    for batch, group, count in [(planted, units, 26), (hidden, pages, 48)]:
        assert len(batch) == len({x.address[:2] for x in batch}) == count
        for x in batch:
            assert x.page in group[x.unit]
            assert text[x.address] == x.original, x.label
            if x.kind:
                assert (x.kind, x.damage) in sl.plant_variants(x.original)
            else:
                assert layer[x.address] == "T"
    return text, layer, planted, hidden


def responses(stage, x):
    folder = BASE / stage / x.unit / f"page{x.page:03}"
    return [
        (c["new"].split(" | ")[0].strip(), c["cert"])
        for c in sl.read_changes(folder)
        if c["id"] == x.token
        and c["verdict"] != "keep"
        and (stage != PLANT or c["verdict"] in ("change", "doubt"))
    ]


def restored(x):
    replies = responses(PLANT, x)
    assert len(replies) <= 1, x.label
    return bool(replies and symbols(replies[0][0]) == symbols(x.original))


def signs(s, arrows=False):
    if arrows:
        s = re.sub(r"\\(to|rightarrow)(?![A-Za-z])", r"\\seq", s)
    return tuple(fnorm(s))


def token_body(t):
    m = re.fullmatch(r"\$([^$]+)\$[.,;:)]*", t.strip())
    return m[1].strip() if m else None


def answer(stage, x):
    """As in maskfscore, score only the first proposed reading."""
    raw, cert = next(iter(responses(stage, x)), ("", None))
    found = re.search(r"\$([^$]+)\$", raw)
    body = (found[1] if found else raw).strip()
    if not body or "¤" in body:
        return None
    return signs(body), signs(body, True), cert


def copy_sets(text, items):
    """Complete tokens at other addresses. Omit all controls hidden in that unit."""
    lookup = defaultdict(set)
    removed = defaultdict(set)
    for a, t in text.items():
        body = token_body(t)
        if body:
            for aliases in (False, True):
                lookup[aliases, signs(body, aliases)].add(a)
    for x in items:
        removed[x.unit].add(x.address)
    out = {}
    for x in items:
        body = token_body(x.original)
        assert body, x.label
        out[x.address] = tuple(
            lookup[alias, signs(body, alias)] - removed[x.unit]
            for alias in (False, True)
        )
    return out
