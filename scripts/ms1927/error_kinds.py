#!/usr/bin/env python3
"""How the word errors of a 1927 reading split into wrong words, missing words and extra words, and where the extra words stand.

    error_kinds.py ARM SUB [--blocks 1-10] [--rows] [--missing]

Evaluator only (opens data/ms1927/reference.json).  The alignment is the scorer's (best window of the reading for the
reference block), with a backtrace: every reference word is matched, substituted or missing, every word of the reading
inside the window is matched, substituted or extra.  Extra words are grouped by the row they stand in; rows of which
at least two thirds are extra are listed with --rows (rows that the transcription does not have: struck text, a
neighbour's insertion read twice, a row from outside the block).  --missing lists the runs of three or more reference
words in a row that the reading does not have, with the row of the last word matched before the gap: ink that no row
frame holds, a second line inside a frame, or a row the readers left empty.
"""
import argparse, collections, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, "scripts"), os.path.join(ROOT, "src")]
from score1927 import words, row_text  # noqa: E402

P = f"{ROOT}/data/ms1927"


def trace(ref, hyp):
    """ops of the scorer's alignment: list of (kind, i, j) with kind in = s d x (equal, substituted, missing, extra)."""
    n, m = len(ref), len(hyp)
    D = [[0] * (m + 1)] + [[i] + [0] * m for i in range(1, n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]), D[i - 1][j] + 1, D[i][j - 1] + 1)
    j = min(range(m + 1), key=lambda k: D[n][k]); i = n; ops = []
    while i > 0:
        if j > 0 and D[i][j] == D[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]):
            ops.append(("=" if ref[i - 1] == hyp[j - 1] else "s", i - 1, j - 1)); i -= 1; j -= 1
        elif D[i][j] == D[i - 1][j] + 1:
            ops.append(("d", i - 1, None)); i -= 1
        else:
            ops.append(("x", None, j - 1)); j -= 1
    return ops[::-1], D[n][min(range(m + 1), key=lambda k: D[n][k])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arm"); ap.add_argument("sub"); ap.add_argument("--blocks", default="1-10"); ap.add_argument("--rows", action="store_true")
    ap.add_argument("--missing", action="store_true")
    a = ap.parse_args()
    lo, hi = (int(x) for x in a.blocks.split("-"))
    m = json.load(open(f"{ROOT}/annotations/ms1927/mapping.json")); m = m.get("pages", m)
    ref = json.load(open(f"{P}/reference.json")); nums = [b["page"] for b in ref]
    names = [x["name"] for x in json.load(open(f"{P}/{a.arm}/pages.json"))]
    tot = collections.Counter(); rows_out = []; gaps = []
    for k, b in enumerate(ref):
        if not lo <= b["page"] <= hi:
            continue
        r = words(b["text"])
        if len(r) < 30:
            continue
        nxt = nums[k + 1] if k + 1 < len(nums) else b["page"] + 2
        hyp, where = [], []
        for n in names:
            if m.get(n) is None or not b["page"] <= m[n] < max(nxt, b["page"] + 1):
                continue
            f = f"{P}/{a.arm}/{a.sub}/{n}.json"
            if not os.path.exists(f):
                f = f"{P}/{a.arm}/readings/{n}.json"
            for l in json.load(open(f))["lines"]:
                ws = words(row_text(l))
                hyp += ws; where += [(n, l["line"], len(ws))] * len(ws)
        if not hyp:                                               # a block whose pages have no reading in this folder
            continue
        ops, e = trace(r, hyp)
        c = collections.Counter(o[0] for o in ops)
        # With no shared word, the earliest optimum is the empty window (all deletions).
        used = c["="] + c["s"] + c["x"]
        tot.update(c); tot["words"] += len(r); tot["errors"] += e; tot["outside the window"] += len(hyp) - used
        per = collections.Counter(where[o[2]][:2] for o in ops if o[0] == "x")
        size = {w[:2]: w[2] for w in where}
        for key, x in sorted(per.items()):
            if x >= 3 and x >= 2 * size[key] / 3:
                tot["extra in rows that are mostly extra"] += x; tot["rows that are mostly extra"] += 1
                rows_out.append((b["page"], key[0], key[1], x, size[key]))
        runs = 0; run = 0
        for o in ops + [("=", 0, 0)]:
            if o[0] == "x":
                run += 1
            else:
                if run >= 4:
                    runs += run
                run = 0
        tot["extra in runs of four or more"] += runs
        run = []; at = None
        for o in ops + [("=", None, None)]:
            if o[0] == "d":
                run.append(r[o[1]])
            else:
                if len(run) >= 3:
                    tot["missing in runs of three or more"] += len(run); gaps.append((b["page"], at, run))
                run = []
                if o[2] is not None:
                    at = where[o[2]][:2]
        print(f"block {b['page']:3d}: {len(r):4d} words, errors {e:3d} = wrong {c['s']:3d} + missing {c['d']:3d} + extra {c['x']:3d}")
    print({k: v for k, v in tot.items()})
    if a.missing:
        for page, at, run in gaps:
            print("   block %d, after %s: %d words missing: %s" % (page, "%s row %d" % at if at else "the start", len(run), " ".join(run)[:110]))
    if a.rows:
        for r in rows_out:
            print("   block %d, %s row %d: %d of %d words extra" % r)


if __name__ == "__main__":
    main()
