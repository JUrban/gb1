"""1929/30 development readings, forced pairs and aligned votes for H51."""

import json
import sys
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [
    str(ROOT / "scripts"),
    str(ROOT / "src"),
    str(HERE.parent / "13-choices"),
]
import scholar_loop as sl
import two_readings as tr
from compare import folds_data

RESERVED = {25, 45, 64, 85, 91, 113}
Line = tuple[str, ...]


def tokens(raw):
    return tuple(t for w in raw.split() if (t := tr.core(w)))


@dataclass(frozen=True)
class Row:
    fold: int
    page: int
    line: int
    first: Line
    text: Line
    final: Line
    sonnet: Line | None

    @property
    def address(self):
        return self.fold, self.page, self.line


@dataclass(frozen=True)
class Site:
    a: Line
    b: Line
    i: int
    j: int
    anchored: bool

    @property
    def pair(self):
        return self.a[self.i], self.b[self.j]

    @property
    def ending(self):
        return sl.pair_kind(*self.pair) == "same stem, other ending"


def load():
    config = json.loads((ROOT / "config/folds.json").read_text())
    pages = {f["fold"]: set(f["pages"]) for f in config["folds"]}
    assert set(config["test_pages_excluded"]) == RESERVED
    rows, refs = [], {}
    for fold, batch in folds_data():
        for t, last, s in batch:
            page, line = t["key"]
            assert page not in RESERVED and page in pages[fold]
            r = Row(
                fold,
                page,
                line,
                tokens(t["first"]),
                tokens(t["strict"]),
                tokens(last["strict"]),
                tokens(s["strict"]) if fold in (0, 1) else None,
            )
            assert r.address not in refs
            rows.append(r)
            refs[r.address] = tokens(t["ref"])
    assert Counter(r.fold for r in rows) == {0: 186, 1: 165, 2: 189}
    return rows, refs


@lru_cache(maxsize=8192)
def singles(a, b):
    return {i: j for i, k, j, h in tr.forced(a, b) if k == i + 1 and h == j + 1}


def sites(a, b, agreements=False):
    fixed = singles(a, b)

    def anchor(i, j):
        if i < 0 or j < 0:
            return i == j == -1
        if i == len(a) or j == len(b):
            return i == len(a) and j == len(b)
        return fixed.get(i) == j and a[i] == b[j]

    for i, j in sorted(fixed.items()):
        if not agreements and a[i] == b[j]:
            continue
        if min(len(a[i]), len(b[j])) < 2 or not (a[i].isalpha() and b[j].isalpha()):
            continue
        yield Site(a, b, i, j, anchor(i - 1, j - 1) and anchor(i + 1, j + 1))


def vote(site, line):
    p = singles(site.a, line).get(site.i)
    q = singles(site.b, line).get(site.j)
    if p is None or p != q:
        return "unplaced"
    if not line[p].isalpha():
        return "nonword"
    x, y = site.pair
    return "a" if line[p] == x else "b" if line[p] == y else "other"


def contests(rows):
    """No transcription argument. The archive reader checked common row metadata."""
    return [
        (r, s) for r in rows if r.sonnet is not None for s in sites(r.text, r.sonnet)
    ]


def strata(r, s):
    yield "all"
    yield f"fold_{r.fold}"
    if s.anchored:
        yield "anchored"
    if s.pair[0] != s.pair[1]:
        yield "endings" if s.ending else "other_pairs"
