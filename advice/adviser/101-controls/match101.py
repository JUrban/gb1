"""Pair an insertion with a masked formula using only the visible H91 display."""

import csv
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
H91 = HERE.parents[2] / "annotations/ms1927/unread_marks_h91"
sys.path.insert(0, str(HERE.parent / "100-copy"))
import visible100 as v  # noqa: E402

TYPES = {
    "formula taken out": "formula",
    "place between words": "empty",
    "asked": "asked",
}
HOLE = "⟦0⟧"


def kinds():
    with (H91 / "places.tsv").open() as f:
        return {
            int(x["number"]): TYPES[x["kind"].split(":")[0]]
            for x in csv.DictReader(f, delimiter="\t")
        }


def main_rows(text):
    """Locate main rows by line offset. Skip both neighbouring page extracts."""
    page = None
    seen = set()
    context = reading = False
    for offset, line in enumerate(text.splitlines()):
        if line.startswith("## Page "):
            page = int(line.removeprefix("## Page "))
            context = reading = False
        elif line.startswith("(the ") and line.endswith("for the context)"):
            context = True
        elif reading and not line.strip():
            context = reading = False
        elif m := v.ROW.fullmatch(line):
            reading = True
            if context:
                continue
            row = int(m[1])
            if page is None or (page, row) in seen or m[2].count("$") % 2:
                raise ValueError("bad primary row")
            seen.add((page, row))
            yield page, row, offset, m[2]


def spans(text):
    # Preserve string offsets, including whitespace within formulas.
    covered = v.MATH.sub(lambda m: "§" * len(m[0]), text)
    return [
        (m.start(), text[m.start() : m.end()]) for m in re.finditer(r"\S+", covered)
    ]


def insert(text, i):
    slots = spans(text)
    if not 0 <= i <= len(slots):
        raise ValueError("bad insertion index")
    if i == len(slots):
        return text + " " + HOLE
    pos = slots[i][0]
    return text[:pos] + HOLE + " " + text[pos:]


def flank(word):
    if word is None:
        return "edge"
    if v.MATH.fullmatch(word):
        return "formula"
    if v.PLAIN.fullmatch(word):
        return "word" if word[-1].isalpha() else "punctuated"
    return "other"


@dataclass(frozen=True)
class Site:
    page: int
    row: int
    index: int
    number: int
    right: int
    types: tuple
    formulas: int
    dirty: bool
    plain: bool
    attached: bool

    @property
    def edge(self):
        return 0 in (self.index, self.right)

    @property
    def shape(self):
        return self.types, min(2, self.formulas), self.dirty, self.plain, self.attached

    @property
    def usable(self):
        return (
            not self.dirty
            and not self.attached
            and "other" not in self.types
            and bool({"word", "punctuated"} & set(self.types))
            and self.index + self.right >= 2
        )

    def distance(self, other):
        return abs(self.index - other.index) + abs(self.right - other.right)


def site(page, row, text, number):
    mark = f"⟦{number}⟧"
    tokens = [w for _, w in spans(text)]
    (i,) = [j for j, w in enumerate(tokens) if mark in w]
    right = len(tokens) - i - 1
    types = (
        flank(tokens[i - 1] if i else None),
        flank(tokens[i + 1] if right else None),
    )
    rest = text.replace(mark, "")
    dirty = any(s in rest for s in ("⟨", "[", "~~", "◌", "?", "⟦", "¤"))
    return Site(
        page,
        row,
        i,
        number,
        right,
        types,
        len(v.MATH.findall(text)),
        dirty,
        v.eligible_empty(text, mark),
        tokens[i] != mark,
    )


def collect(text):
    queries = {}
    candidates = []
    for page, row, _, line in main_rows(text):
        ids = v.GAP.findall(line)
        if ids:
            for num in map(int, ids):
                if num in queries:
                    raise ValueError("duplicate question")
                queries[num] = site(page, row, line, num)
        else:
            for i in range(len(spans(line)) + 1):
                gap = site(page, row, insert(line, i), 0)
                if gap.usable:
                    candidates.append(gap)
    if len(queries) != len(v.GAP.findall(text)):
        raise ValueError("questions outside main rows")
    return queries, candidates


@dataclass(frozen=True)
class Pair:
    target: Site
    gap: Site

    @property
    def address(self):
        t, g = self.target, self.gap
        return t.page, t.row, t.index, g.row, g.index

    @property
    def cost(self):
        return self.target.distance(self.gap)


def options(positives, candidates):
    lookup = defaultdict(list)
    for c in candidates:
        if c.usable:
            lookup[c.page, c.shape].append(c)
    by_page = defaultdict(list)
    for p in positives:
        for c in lookup[p.page, p.shape]:
            if p.row != c.row:
                by_page[p.page].append(Pair(p, c))
    return by_page


def rank(pairs):
    return sum(p.cost for p in pairs), tuple(p.address for p in pairs)


def choose(by_page, limit=8, edge_goal=3, formula_goal=3):
    """One option per page. Retain the cheapest partial choice for each count triple."""
    table = {(0, 0, 0): ()}
    for page in sorted(by_page):
        nxt = table.copy()
        for (n, edges, math), previous in table.items():
            if n >= limit:
                continue
            for pair in by_page[page]:
                key = n + 1, edges + pair.gap.edge, math + (pair.gap.formulas > 0)
                proposal = previous + (pair,)
                if key not in nxt or rank(proposal) < rank(nxt[key]):
                    nxt[key] = proposal
        table = nxt

    def objective(k):
        return (-k[0], abs(k[1] - edge_goal) + abs(k[2] - formula_goal), rank(table[k]))

    return table[min(table, key=objective)]


def plan(text, roles):
    q, candidates = collect(text)
    if set(q) != set(roles):
        raise ValueError("question list mismatch")
    groups = {
        kind: [q[i] for i in sorted(q) if roles[i] == kind] for kind in TYPES.values()
    }
    by_page = options(groups["formula"], candidates)
    return groups, candidates, by_page, choose(by_page)
