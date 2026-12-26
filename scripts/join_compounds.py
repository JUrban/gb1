#!/usr/bin/env python
"""Compounds that a reading writes as two words (notebook H33; no reader, CPU only).

    GB_NO_1927=1 python scripts/join_compounds.py score [--plan PLAN.json] [-v]

Two neighbouring words of one row, no stop between them, each of three letters or more, are joined when
  A. the joined word stands in the general word list and its count is at least a twentieth of the count of the
     rarer part; or
  B. the joined word occurs as one word at least twice in the same manuscript's reading and at least as often as
     the two words side by side.
`score` counts every join alone and all together against the transcription (folds 0-2 of 1929/30, blind reading)
and against the draft of the 1927 notebook (development blocks; with --plan the held-back blocks, sums only)."""
import argparse, collections, json, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "scripts", "ms1927"), os.path.join(HERE, "scripts"), os.path.join(HERE, "src"), HERE]
FREQ = os.path.join(HERE, "data/ext/freq/de_full.txt")
core = lambda t: re.sub(r"[^a-zäöü]", "", (t or "").lower().replace("ß", "ss"))
plain = lambda t: bool(re.fullmatch(r"[(„\"]*[A-Za-zÄÖÜäöüß]{3,}", t))                  # a word with nothing after it
word = lambda t: bool(re.fullmatch(r"[A-Za-zÄÖÜäöüß]{3,}[.,;:!?)“\"]*", t))            # a word with nothing before it
_F = {}


def freq():
    if not _F:
        for ln in open(FREQ, encoding="utf-8"):
            w, _, n = ln.rstrip("\n").rpartition(" ")
            if w and n.isdigit():
                w = core(w); _F[w] = _F.get(w, 0) + int(n)
    return _F


def own(rows):
    """(count of every word, count of every pair of neighbours) of a manuscript's reading; rows are lists of tokens."""
    V1, V2 = collections.Counter(), collections.Counter()
    for r in rows:
        c = [core(t) for t in r]; V1.update(x for x in c if x); V2.update((x, y) for x, y in zip(c, c[1:]) if x and y)
    return V1, V2


def by_rule(a, b, V1, V2):
    """'' or the rules (A, B, AB) by which the neighbours a b are one word."""
    if not (plain(a) and word(b)):
        return ""
    x, y = core(a), core(b); j = x + y; F = freq(); out = ""
    if F.get(j, 0) >= 3 and 20 * F[j] >= min(F.get(x, 0), F.get(y, 0)):
        out += "A"
    if V1 is not None and V1.get(j, 0) >= 2 and V1[j] >= V2.get((x, y), 0):
        out += "B"
    return out


def joins(row, V1=None, V2=None):
    """[(index of the first word, rules)] of a row, left to right; a word takes part in one join only."""
    out, i = [], 0
    while i + 1 < len(row):
        r = by_rule(row[i], row[i + 1], V1, V2)
        if r:
            out.append((i, r)); i += 2
        else:
            i += 1
    return out


def joined(row, at):
    """The row with the words at the given indices joined to their right neighbours."""
    at = set(at); out, i = [], 0
    while i < len(row):
        if i in at and i + 1 < len(row):
            out.append(row[i] + row[i + 1].lower()); i += 2
        else:
            out.append(row[i]); i += 1
    return out


def dist(r, h):
    prev = list(range(len(h) + 1))
    for i, x in enumerate(r, 1):
        cur = [i] + [0] * len(h)
        for j, y in enumerate(h, 1):
            cur[j] = min(prev[j - 1] + (x != y), prev[j] + 1, cur[j - 1] + 1)
        prev = cur
    return prev[-1]


def tally(T, name, rules, d):
    for arm in ("A", "B", "A or B"):
        if (arm == "A or B") or arm in rules:
            T[(name, arm, "joined")] += 1
            T[(name, arm, "mended" if d < 0 else "broken" if d > 0 else "no change in the count")] += 1


def folds(T, v):
    import scholar_words as SW, cv
    pages = [p for k in (0, 1, 2) for p in sorted(cv.load_folds()["folds"][k]["pages"])]; R = {}
    for p in pages:
        try:
            R[p] = SW.page_reading(p)
        except FileNotFoundError:
            pass
    V1, V2 = own([r["toks"] for rows in R.values() for r in rows]); name = "1929/30, folds 0 to 2"
    for p, rows in R.items():
        for r in rows:
            if r["ref"] is None:
                continue
            x = [c for c in (core(t) for t in r["ref"] if "¤" not in t) if c]; h0 = [c for c in (core(t) for t in r["toks"] if "¤" not in t) if c]
            e0 = dist(x, h0); T[(name, "", "differences before")] += e0; J = joins(r["toks"], V1, V2)
            for i, rules in J:
                h = [c for c in (core(t) for t in joined(r["toks"], [i]) if "¤" not in t) if c]; d = dist(x, h) - e0; tally(T, name, rules, d)
                if v:
                    print(f"   p{p} r{r['row']}: {r['toks'][i]} {r['toks'][i + 1]} [{rules}] {d:+d}")
            for arm in ("A", "B", "A or B"):
                at = [i for i, rules in J if arm == "A or B" or arm in rules]
                h = [c for c in (core(t) for t in joined(r["toks"], at) if "¤" not in t) if c]; T[(name, arm, "differences after")] += dist(x, h)


def notebook(T, v, plan):
    import collate as C, scholar_pages as SP
    M = f"{HERE}/annotations/ms1927/mapping.json"; rows = []
    for run, mp in (("LAY", M), ("C10_TL2", M), ("N79", f"{HERE}/data/ms1927/mapping_all.json")):    # the notebook's own reading, for rule B
        C.setup(f"{HERE}/data/ms1927/{run}", mp)
        for n, L in C.run_lists().items():
            rows += [[t["text"] for t in ts if not t["struck"]] for _, ts in SP.segments(L, n)]
    V1, V2 = own(rows)

    def block(name, b, A, pages, show):
        r = C.S.words(C.a.refnc[b]); hyp = lambda A_: [w for n in pages for w in C.wordlist(A_[n])]
        e0 = C.S.pieces(r, hyp(A), 2, 15)[0]; T[(name, "", "differences before")] += e0; T[(name, "", "words of the draft")] += len(r); J = []
        for n in pages:
            pos = {id(t): i for i, t in enumerate(A[n])}
            for _, ts in SP.segments(A[n], n):
                ts = [t for t in ts if not t["struck"]]
                J += [(n, pos[id(ts[i])], pos[id(ts[i + 1])], rules) for i, rules in joins([t["text"] for t in ts], V1, V2)]

        def with_joins(sel):
            B = {n: [dict(t) for t in A[n]] for n in pages}
            for n, i, j, _ in sel:
                B[n][i]["text"] = B[n][i]["text"] + B[n][j]["text"].lower(); B[n][j]["struck"] = True
            return B
        for q in J:
            d = C.S.pieces(r, hyp(with_joins([q])), 2, 15)[0] - e0; tally(T, name, q[3], d)
            if show:
                print(f"   block {b}: {A[q[0]][q[1]]['text']} {A[q[0]][q[2]]['text']} [{q[3]}] {d:+d}")
        for arm in ("A", "B", "A or B"):
            T[(name, arm, "differences after")] += C.S.pieces(r, hyp(with_joins([q for q in J if arm == "A or B" or arm in q[3]])), 2, 15)[0]

    C.setup(f"{HERE}/data/ms1927/LAY", M, key=True); ED = C.all_edits(open(f"{HERE}/data/ms1927/dev_collation_dirs.txt").read().strip().split(","))
    for b in (1, 2, 3, 4, 6, 7, 8, 9, 10):
        _, _, A, _ = SP.block_state(b, ED, 60); block("notebook, development blocks (after the second pass)", b, A, C.block_pages(b), v)
    for b, x in (json.load(open(plan)).items() if plan else ()):
        C.setup(os.path.join(HERE, "data/ms1927", x["run"]), os.path.join(HERE, x["map"]), key=True)
        block("notebook, held-back blocks (before the second pass; sums only)", int(b), C.run_lists(), x["pages"], False)
    return V1, V2


def cmd_score(a):
    T = collections.Counter(); folds(T, a.v); notebook(T, a.v, a.plan); last = None
    for (name, arm, what), n in T.items():
        if name != last:
            print(name); last = name
        print(f"   {('rule ' + arm + ': ') if arm else ''}{what}: {n}")


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("score"); p.add_argument("--plan"); p.add_argument("-v", action="store_true"); p.set_defaults(f=cmd_score)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
