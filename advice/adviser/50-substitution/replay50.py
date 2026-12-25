"""Read only four public H10 development pages. Keep each formula tied to a row."""

import csv
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
import alignfmt
import formulas
import lmtext
import score1927
import texparse

# Page: (collator, number of page tokens, clean rows, normalised clean words).
PAGES = {
    30: (1, 184, 14, 97),
    53: (2, 161, 19, 70),
    89: (3, 188, 14, 117),
    118: (4, 137, 14, 77),
}
MACROS = {"seq": r"\to", **{"fr" + s: r"\mathfrak{" + s + "}" for s in "ABFN"}}
ARCHIVE = ROOT / "annotations/collation_2930"


@dataclass(frozen=True)
class Span:
    start: int
    end: int
    symbols: tuple

    def __post_init__(self):
        if self.end < self.start or not self.symbols:
            raise ValueError("empty span")


def norm(tex):
    return tuple(formulas.fnorm(formulas.expand(tex, MACROS)))


def merge(spans, mode):
    """Never join across skipped positions or across rows."""
    if mode not in ("strict", "less", "adjacent"):
        raise ValueError("unknown grouping")
    units = []
    for s in spans:
        if units and s.start <= units[-1].end:
            raise ValueError("unordered or overlapping units")
        if units and units[-1].end + 1 == s.start:
            a = units[-1]
            relation = a.symbols[-1] == "<" and s.symbols[0] == "("
            if mode == "adjacent" or (mode == "less" and relation):
                units[-1] = Span(a.start, s.end, a.symbols + s.symbols)
                continue
        units.append(s)
    return units


def clean(page):
    _, size, nrows, nwords = PAGES[page]
    md = (ROOT / f"transcription/de/p{page:03}.md").read_text()
    # Token 49 is outside every alignment on 118. It must occupy one index.
    if page == 118:
        if md.count("[Erst?]") != 1:
            raise ValueError("changed unassigned token")
        md = md.replace("[Erst?]", "Erst")
    tokens = texparse.tokenize_block(md)
    if len(tokens) != size:
        raise ValueError("tokenisation drift")
    chosen = set()
    out = {}
    for ln in (ROOT / f"annotations/align/p{page:03}.txt").read_text().splitlines():
        body = ln.partition("#")[0].strip()
        if not body:
            continue
        label, spec = body.split(None, 1)
        ids = alignfmt.parse_spec(spec)
        if label.endswith("!") or not isinstance(ids, list):
            continue
        row = int(label)
        if (
            row in out
            or chosen.intersection(ids)
            or len(ids) != len(set(ids))
            or 49 in ids
            and page == 118
        ):
            raise ValueError("row or index conflict")
        chosen.update(ids)
        out[row] = [
            Span(i, i, norm(tokens[i]["t"])) for i in ids if tokens[i]["k"] == "m"
        ]
    words = score1927.words(lmtext.toks_to_text([tokens[i] for i in sorted(chosen)]))
    if (len(out), len(words)) != (nrows, nwords):
        raise ValueError("incorrect selection")
    return out, [tokens[i] for i in sorted(chosen)]


def edits(page, keys):
    path = ARCHIVE / f"c{PAGES[page][0]}/page{page:03}"
    out = {r: [] for r in keys}
    slots = set()
    with (path / "rows.tsv").open() as f:
        records = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        next(records)
        for label, source, *_ in records:
            row = int(label[1:])
            if row in keys:
                for word in source.split():
                    if "¤" in word:
                        if word.count("¤") != 1:
                            raise ValueError("multiple marks in one token")
                        slots.add((row, int(word.split(":", 1)[0])))
    with (path / "edits.tsv").open() as f:
        for label, op, position, tex, cert, _ in csv.reader(
            f, delimiter="\t", quoting=csv.QUOTE_NONE
        ):
            row = int(label[1:])
            if row not in keys or int(cert) < 60 or op != "formula":
                continue
            j = int(position)
            if (row, j) not in slots or not re.fullmatch(r"\$[^$]+\$", tex):
                raise ValueError("unplaced or composite edit")
            slots.remove((row, j))
            out[row].append(Span(j, j, norm(tex)))
    if slots:
        raise ValueError("unresolved marks")
    return out


def load():
    pages = {}
    for page in PAGES:
        keys, _ = clean(page)
        read = edits(page, keys)
        for row in sorted(keys):
            pages[page, row] = (keys[row], read[row])
    return pages


def align(ref, hyp):
    """Global order, exact fractional edit costs. Diagonal preferred on ties."""
    n, m = len(ref), len(hyp)
    d = [[Fraction(i + j) for j in range(m + 1)] for i in range(n + 1)]
    step = {}
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            a, b = ref[i - 1].symbols, hyp[j - 1].symbols
            pair = Fraction(formulas.dist(a, b), max(len(a), len(b)))
            d[i][j], step[i, j] = min(
                (d[i - 1][j - 1] + pair, 0), (d[i][j - 1] + 1, 1), (d[i - 1][j] + 1, 2)
            )
    path = []
    while n or m:
        direction = step[n, m] if n and m else 1 if m else 2
        path.append(
            (
                ref[n - 1] if direction != 1 else None,
                hyp[m - 1] if direction != 2 else None,
            )
        )
        n -= int(direction != 1)
        m -= int(direction != 2)
    return path[::-1]


def audit(rows, mode):
    by_page = {
        p: Counter(key=0, read=0, exact=0, changed=0, missing=0, extra=0) for p in PAGES
    }
    different = []
    for (page, row), (ref, hyp) in rows.items():
        st = by_page[page]
        a, b = merge(ref, mode), merge(hyp, mode)
        st.update(key=len(a), read=len(b))
        for x, y in align(a, b):
            if x and y and x.symbols == y.symbols:
                st["exact"] += 1
                continue
            kind = "extra" if x is None else "missing" if y is None else "changed"
            st[kind] += 1
            different.append(
                [
                    page,
                    row,
                    kind,
                    None if x is None else x.start,
                    None if y is None else y.start,
                ]
            )
    totals = {k: sum(st[k] for st in by_page.values()) for k in by_page[30]}
    return {"total": totals, "by_page": by_page, "nonmatches": different}


def report():
    rows = load()
    result = {mode: audit(rows, mode) for mode in ("strict", "less", "adjacent")}
    result["selection"] = {
        "rows": len(rows),
        "words": sum(v[3] for v in PAGES.values()),
    }
    return result


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
