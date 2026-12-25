#!/usr/bin/env python3
"""A second, independent reading of the formulas, set beside the collator's.

The second reader gets the collator's packet without the collator's answers and the sheet `config/formula_reader.md`,
and writes `edits.tsv` with `formula`, `insert` and `delete` lines only.  This script applies that reading to the
run's own token lists (so a formula lands at the same mark as the collator's), pairs the formulas of the two readings
row by row, and writes the collated token lists again with one more field on every formula:

    second = {"text": the second reader's formula or null, "same": true | false}

`same` is true when the two are identical symbol for symbol after normalisation (`src/formulas.py`).  Formulas at
the same formula mark are compared with each other; only formulas without a mark are paired by likeness (the other
worker's review, advice/adviser/47-formula-marks).  `collate.py
edition` prints a formula of four or more symbols that the second reader typed differently, or not at all, as
doubtful.  Measured on eight pages of the 1929/30 manuscript (notebook, 25 Dec 2026, H12): where two readings of a
formula of four or more symbols agree, it is right as written at 54 of 57; where they differ, the collator's is
right at 1 of 14.

usage: formula_check.py RUN APPLIED DIRS --map MAP --out OUT --by MODEL
"""
from __future__ import annotations
import argparse, collections, json, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(HERE, "scripts", "ms1927"), os.path.join(HERE, "scripts"), os.path.join(HERE, "src")]
import collate as C                                      # noqa: E402
from formulas import fnorm, dist                         # noqa: E402

FORMULA = re.compile(r"^\$[^$]+\$$")


def symbols(text):
    return tuple(fnorm(text) or ())


def length_class(n):
    return "1-3" if n <= 3 else "4-10" if n <= 10 else "11+"


def formulas_by_row(tokens, page):
    """{(page the ink is on, row): [(index in tokens, symbols, text)]} of the formulas that are not struck out."""
    rows = collections.defaultdict(list)
    for i, t in enumerate(tokens):
        if not t["struck"] and FORMULA.match(t["text"]) and symbols(t["text"]):
            rows[(t.get("pg") or page, t["row"])].append((i, symbols(t["text"]), t["text"], t.get("k")))
    return rows


def pair_by_mark(first, second):
    """Pairs (i, j) of the formulas of one row.  Two formulas that stand at the same formula mark (the same word
    number of the reading both readers were shown) belong together whatever they say; a mark that the second reader
    deleted or left alone must not lend its formula's partner to a neighbour.  Formulas without a mark (inserted, or
    a later piece of a split formula) and those whose mark the other reader has no formula at are paired by what
    they share, in order (`pair`)."""
    at = {}
    for j, f in enumerate(second):
        if f[3] is not None:
            at.setdefault(f[3], j)
    out, used = [], set()
    for i, f in enumerate(first):
        j = at.get(f[3]) if f[3] is not None else None
        if j is not None and j not in used:
            out.append((i, j)); used.add(j)
    ri = [i for i in range(len(first)) if i not in {i for i, _ in out}]; rj = [j for j in range(len(second)) if j not in used]
    marks1 = {f[3] for f in first if f[3] is not None}; marks2 = {f[3] for f in second if f[3] is not None}
    for i, j in pair([first[i] for i in ri], [second[j] for j in rj]):
        a, b = (ri[i] if i is not None else None), (rj[j] if j is not None else None)
        if a is not None and b is not None and first[a][3] is not None and second[b][3] is not None:
            out += [(a, None), (None, b)]                   # two different marks: not the same formula
        else:
            out.append((a, b))
    return sorted(out, key=lambda x: (x[0] if x[0] is not None else len(first), x[1] if x[1] is not None else -1))


def pair(first, second):
    """Pairs (i, j) of two lists of formulas of one row, in order; a formula pairs with the one it shares most with."""
    n, m = len(first), len(second)
    cost = lambda a, b: dist(list(a), list(b)) / max(len(a), len(b), 1)
    D = [[float(j) for j in range(m + 1)]]
    for i in range(1, n + 1):
        row = [float(i)] + [0.0] * m
        for j in range(1, m + 1):
            row[j] = min(D[-1][j - 1] + cost(first[i - 1][1], second[j - 1][1]), D[-1][j] + 1, row[j - 1] + 1)
        D.append(row)
    i, j, out = n, m, []
    while i or j:
        if i and j and abs(D[i][j] - (D[i - 1][j - 1] + cost(first[i - 1][1], second[j - 1][1]))) < 1e-9:
            out.append((i - 1, j - 1)); i -= 1; j -= 1
        elif i and abs(D[i][j] - (D[i - 1][j] + 1)) < 1e-9:
            out.append((i - 1, None)); i -= 1
        else:
            out.append((None, j - 1)); j -= 1
    return out[::-1]


def compare(tokens, other, page, read=None):
    """Mark the formulas of `tokens` with the second reading `other`; returns counts and the formulas only `other` has.
    `read`: the pages the second reader had (rows of another page stand in a page's text where the writer's mark puts
    them; they are compared only if that page was read a second time too)."""
    A, B = formulas_by_row(tokens, page), formulas_by_row(other, page); cnt = collections.Counter(); extra = []
    for t in tokens:
        t.pop("second", None)
    for key in sorted(set(A) | set(B)):
        if read is not None and key[0] not in read:
            continue
        for i, j in pair_by_mark(A.get(key, []), B.get(key, [])):
            if i is None:
                extra.append(dict(pg=key[0], row=key[1], text=B[key][j][2])); cnt["only the second reader"] += 1
                continue
            idx, sym = A[key][i][:2]; k = length_class(len(sym))
            if j is None:
                tokens[idx]["second"] = dict(text=None, same=False); cnt[(k, "no formula there")] += 1
            else:
                same = sym == B[key][j][1]
                tokens[idx]["second"] = dict(text=B[key][j][2], same=same); cnt[(k, "same" if same else "different")] += 1
    return cnt, extra


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("run"); ap.add_argument("applied"); ap.add_argument("dirs"); ap.add_argument("--map", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--by", required=True, help="the second reader, e.g. the model's name")
    a = ap.parse_args()
    C.setup(a.run, a.map); ED = C.all_edits([d for d in a.dirs.split(",") if d])
    ED = {n: [e for e in es if e["op"] in ("formula", "insert", "delete", "new")] for n, es in ED.items()}       # nothing else is the second reader's to say
    second, _, _ = C.apply_pages(ED, 0); os.makedirs(a.out, exist_ok=True); tot = collections.Counter(); pages = 0
    for name in sorted(second):                            # the pages read a second time and the pages that hold rows of theirs
        ap_ = f"{a.applied}/{name}.json"
        if not os.path.exists(ap_):
            continue
        A = json.load(open(ap_, encoding="utf-8")); cnt, extra = compare(A["tokens"], second[name], name, set(ED))
        if name not in ED and not sum(cnt.values()):
            continue
        A["second_formula_reading"] = dict(by=a.by, formulas_only_the_second_reader_has=extra)
        json.dump(A, open(f"{a.out}/{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0); tot.update(cnt); pages += 1
    print(f"{pages} pages with a second reading of the formulas by {a.by}")
    for k in ("1-3", "4-10", "11+"):
        s, d, n = tot[(k, "same")], tot[(k, "different")], tot[(k, "no formula there")]
        print(f"   {k:5s} symbols: {s + d + n:4d} formulas of the collator; the second reader has the same {s}, another {d}, none {n}")
    print(f"   formulas only the second reader has: {tot['only the second reader']}")


if __name__ == "__main__":
    main()
