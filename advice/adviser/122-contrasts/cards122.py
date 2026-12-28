"""Study 122. Render one sheet at a time, using machine proposals for the questions."""

import argparse
import json
import random
import sys
import tarfile
from collections import defaultdict
from dataclasses import dataclass
from math import comb, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / d) for d in ("121-passages", "68-witness")]
import panel68 as a
import passages121 as s

SEED = 122


def index():
    if (
        set(s.prepare75.PAGES) != set(range(1, 126)) - s.EXCLUDE
        or s.EXCLUDE != a.RESERVED
    ):
        raise ValueError("check study split")
    pages = s.prepare75.rows()
    return s.Pages(
        {(p, r): s.words(t) for p, leaf in pages.items() for r, (_, t) in leaf.items()}
    )


def machines():
    out = {}
    with tarfile.open(a.ROOT / "reports/correct_a1_lmb_look_v1.tar.gz") as f:
        for fold in range(3):
            with f.extractfile(f"score_look_opus_f{fold}.json") as fp:
                for line in json.load(fp)["rows"]:
                    p, r = line["key"]
                    if p not in s.prepare75.PAGES or (p, r) in out:
                        raise ValueError("unexpected address")
                    out[p, r] = a.tokens(line["first"]), a.tokens(line["strict"])
    if len(out) != 540:
        raise ValueError("unexpected row count")
    return out


@dataclass(frozen=True)
class Contest:
    page: int
    row: int
    site: a.Site
    masked: tuple

    @property
    def pair(self):
        return tuple(sorted(self.site.pair))

    @property
    def address(self):
        return self.page, self.row, self.site.j

    @property
    def kind(self):
        if self.site.ending:
            return "ending"
        if max(map(len, self.pair)) <= 4:
            return "short"
        return "other"


def contests(data):
    for (p, r), (left, right) in sorted(data.items()):
        sites = list(a.sites(left, right))
        slots = {t.j for t in sites}
        for t in sites:
            masked = tuple(
                "[?]" if k == t.j else "[…]" if k in slots else w
                for k, w in enumerate(right)
            )
            yield Contest(p, r, t, masked)


def starts(book, loc):
    p, r = loc
    lo, hi = book.keys[p][0], book.keys[p][-1]
    return {(p, i) for i in range(max(lo, r - 4), min(hi - 4, r) + 1)}


def chance(book, x, y):
    """Probability of a common window after randomizing the y rows on each page."""

    def miss(p):
        lo, hi = book.keys[p][0], book.keys[p][-1]
        n = hi - lo + 1
        positions = {j for r in x[p] for j in range(max(lo, r - 4), min(hi, r + 4) + 1)}
        return comb(n - len(positions), len(y[p])) / comb(n, len(y[p]))

    return 1 - prod(miss(p) for p in sorted(x.keys() & y.keys()))


def occurrences(book, source, word):
    found = defaultdict(set)
    for p, r in book.locations.get(word, ()):
        if s.distant(p, source):
            found[p].add(r)
    return found


def windows(book, where):
    return {k for p, rows in where.items() for r in rows for k in starts(book, (p, r))}


@dataclass
class Evidence:
    left: dict
    right: dict
    spans: set
    null: float

    @property
    def pages(self):
        return {p for p, _ in self.spans}

    @property
    def together(self):
        return any(
            self.left[p] & self.right[p] for p in self.left.keys() & self.right.keys()
        )


def evidence(book, q):
    x, y = (occurrences(book, q.page, w) for w in q.pair)
    return Evidence(
        x,
        y,
        windows(book, x) & windows(book, y),
        (chance(book, x, y) + chance(book, y, x)) / 2,
    )


def select(book, pool, limit=16):
    rng = random.Random(SEED)
    choices = [(q, e) for q, e in pool if e.spans and q.page not in (87, 100)]
    rng.shuffle(choices)

    def size(item):
        lens = list(map(len, item[0].pair))
        return -min(lens), -sum(lens)

    used_pages = set()
    used_pairs = set()
    donors = set()
    cards = []
    for q, e in sorted(choices, key=size):
        if len(cards) >= limit:
            break
        if q.page in used_pages | donors or q.pair in used_pairs:
            continue
        terms = s.stemset(q.masked) - {s.search.stem(w) for w in q.pair}
        options = [k for k in e.spans if k[0] not in used_pages]
        if not options:
            continue
        where = min(options, key=lambda k: (-len(terms & book.windows[k]), k))
        used_pages.add(q.page)
        used_pairs.add(q.pair)
        donors.add(where[0])
        words = list(q.pair)
        rng.shuffle(words)
        cards.append((q, tuple(words), where))
    if used_pages & donors:
        raise ValueError("card pages exposed")
    rng.shuffle(cards)
    return cards


def sheet(book, cards, show):
    lines = []
    for i, (q, choices, key) in enumerate(cards, 1):
        lines.append(
            f"{i:02}    A={choices[0]}   B={choices[1]}    {' '.join(q.masked)}"
        )
        if show:
            p, j = key
            lines.append(
                " | ".join(
                    " ".join(
                        w.upper() if w in choices else w
                        for w in book.rows.get((p, r), ())
                    )
                    or "…"
                    for r in range(j, j + 5)
                )
            )
    return "\n".join(lines)


def build():
    book = index()
    pool = [(q, evidence(book, q)) for q in contests(machines())]
    return book, pool, select(book, pool)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=("local", "parallel"))
    args = ap.parse_args()
    book, _, cards = build()
    print(sheet(book, cards, args.mode == "parallel"))
