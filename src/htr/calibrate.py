"""Calibrate the per-word confidence of the decoder on held-out pages.

The decoder's "posterior" of a word is its share of the n-best probability mass.
That number is over-confident (the n-best list is short and its entries are
correlated).  Here it is mapped to an honest probability of being correct:

  1. temperature T on the n-best scores, chosen to minimise the negative
     log-likelihood of word correctness on the calibration pages;
  2. isotonic regression (pool-adjacent-violators) from the tempered posterior
     to the observed frequency of correct words.

A word of the 1-best reading counts as correct if the word-level edit alignment
with the reference line maps it onto an identical reference word.

  python src/htr/calibrate.py --model M --fit dev  --out models/lm/calibration.json
  python src/htr/calibrate.py --model M --test test --cal models/lm/calibration.json   # reliability table
"""
from __future__ import annotations

import argparse, difflib, json, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from htr.data import DEV_PAGES, TEST_PAGES  # noqa: E402
from htr.decode import confusion  # noqa: E402
from htr.evaluate import run  # noqa: E402


def word_records(items, temperature=1.0):
    """[(posterior, correct)] for every word of the 1-best reading of clean lines."""
    out = []
    for it in items:
        if it["approx"] or not it.get("nbest"):
            continue
        cn = confusion(it["nbest"], temperature=temperature)
        hyp, ref = [w for w, _, _ in cn], it["text"].split()
        ok = [False] * len(hyp)
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=hyp, b=ref, autojunk=False).get_opcodes():
            if tag == "equal":
                for k in range(i1, i2):
                    ok[k] = True
        out += [(p, o) for (_, p, _), o in zip(cn, ok)]
    return out


def pav(x, y):
    """Isotonic regression; returns breakpoints (xs, ys) of a non-decreasing step function."""
    order = np.argsort(x)
    x, y = np.asarray(x, float)[order], np.asarray(y, float)[order]
    blocks = [[xi, xi, yi, 1.0] for xi, yi in zip(x, y)]          # lo, hi, mean, weight
    i = 0
    while i < len(blocks) - 1:
        if blocks[i][2] > blocks[i + 1][2] + 1e-12:
            a, b = blocks[i], blocks.pop(i + 1)
            w = a[3] + b[3]
            blocks[i] = [a[0], b[1], (a[2] * a[3] + b[2] * b[3]) / w, w]
            i = max(i - 1, 0)
        else:
            i += 1
    return [b[1] for b in blocks], [b[2] for b in blocks]


def apply_cal(cal, p):
    xs, ys = cal["x"], cal["y"]
    k = int(np.searchsorted(xs, p, side="left"))
    return float(ys[min(k, len(ys) - 1)])


def reliability(recs, cal=None, bins=(0, .3, .6, .9, 1.0001)):
    rows = []
    P = np.array([apply_cal(cal, p) if cal else p for p, _ in recs]); O = np.array([o for _, o in recs], float)
    for a, b in zip(bins, bins[1:]):
        m = (P >= a) & (P < b)
        rows.append(dict(range=f"{a:.1f}-{min(b, 1.0):.1f}", n=int(m.sum()), mean_conf=float(P[m].mean()) if m.any() else None,
                         accuracy=float(O[m].mean()) if m.any() else None))
    ece = sum(r["n"] * abs(r["mean_conf"] - r["accuracy"]) for r in rows if r["n"]) / max(1, len(recs))
    return rows, ece, float(O.mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--lm", default="/project/models/lm")
    ap.add_argument("--fit", default=None)
    ap.add_argument("--test", default=None)
    ap.add_argument("--cal", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--alpha", type=float, default=0.6)
    ap.add_argument("--beta", type=float, default=1.5)
    a = ap.parse_args()
    pg = lambda s: DEV_PAGES if s == "dev" else TEST_PAGES if s == "test" else [int(x) for x in s.split(",")]
    kw = dict(alpha=a.alpha, beta=a.beta)
    if a.fit:
        _, items = run(a.model, pg(a.fit), a.lm, kw)
        best = None
        for T in (1, 2, 3, 5, 8, 12, 20):
            r = word_records(items, T)
            p = np.clip(np.array([x for x, _ in r]), 1e-4, 1 - 1e-4); o = np.array([y for _, y in r], float)
            nll = float(-(o * np.log(p) + (1 - o) * np.log(1 - p)).mean())
            print(f"T={T:<3} words {len(r)}  NLL {nll:.4f}")
            if best is None or nll < best[0]:
                best = (nll, T, r)
        _, T, r = best
        xs, ys = pav([p for p, _ in r], [float(o) for _, o in r])
        cal = dict(temperature=T, x=xs, y=ys, n=len(r), pages=pg(a.fit), model=a.model, decoder=kw)
        rows, ece, acc = reliability(r, cal)
        print(f"chosen T={T}; word accuracy {acc:.3f}; after calibration ECE {ece:.3f}")
        if a.out:
            json.dump(cal, open(a.out, "w"), indent=1)
    if a.test:
        cal = json.load(open(a.cal))
        _, items = run(a.model, pg(a.test), a.lm, kw)
        r = word_records(items, cal["temperature"])
        raw_rows, raw_ece, acc = reliability(word_records(items, 1.0))
        rows, ece, acc = reliability(r, cal)
        print(f"word accuracy {acc:.3f}; ECE raw {raw_ece:.3f} -> calibrated {ece:.3f}")
        for row in rows:
            print(row)
        if a.out and not a.fit:
            json.dump(dict(rows=rows, ece=ece, raw_ece=raw_ece, accuracy=acc, raw_rows=raw_rows), open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
