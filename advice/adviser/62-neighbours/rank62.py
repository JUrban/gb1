"""Out-of-fold priorities for the next few words to review. No text is emitted."""

import argparse
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from math import comb, log1p
from pathlib import Path

import numpy as np

from audit62 import numeric, place, trace, words
from source62 import load


@dataclass(frozen=True)
class Site:
    fold: int
    page: int
    line: int
    pos: int
    x: tuple
    bad: bool
    opened: bool


def sites(rows):
    pages = defaultdict(set)
    for r in rows:
        for w in words(r.final):
            pages[w].add(r.page)

    for r in rows:
        final, selections, confirmed, _ = place(r)
        initial, strict = words(r.initial), words(r.strict)
        flags = selections["both"]
        wrong = trace(final, words(r.ref)).missed
        for i, w in enumerate(final):
            if i in flags:
                continue
            x = (
                log1p(len(w)),
                len(w) <= 2,
                log1p(len(pages[w]) - 1),
                log1p(len(final)),
                i == 0 or i == len(final) - 1,
                i in selections["since_first"],
                i - 1 in flags or i + 1 in flags,
                strict != initial,
                strict != final,
                i in confirmed,
                (100 - confirmed.get(i, 100)) / 15,
            )
            yield Site(r.fold, r.page, r.line, i, x, i in wrong, bool(flags))


def fit(train, y, test):
    """Newton steps for summed Bernoulli loss + half squared slopes."""
    mean, sd = train.mean(axis=0), train.std(axis=0)
    sd[sd < 1e-12] = 1

    def design(x):
        return np.column_stack((np.ones(len(x)), (x - mean) / sd))

    a = design(train)
    penalty = np.eye(a.shape[1])
    penalty[0, 0] = 0

    def loss(w):
        z = a @ w
        return np.sum(np.logaddexp(0, z) - z * y) + 0.5 * (w[1:] @ w[1:])

    w = np.zeros(a.shape[1])
    for _ in range(80):
        p = np.exp(-np.logaddexp(0, -a @ w))
        g = a.T @ (p - y) + penalty @ w
        if np.max(np.abs(g)) < 1e-7:
            return design(test) @ w
        h = (a.T * (p * (1 - p))) @ a + penalty
        delta = np.linalg.solve(h, g)
        step = 1
        while loss(w - step * delta) > loss(w) + 1e-10:
            step *= 0.5
            if step < 1e-12:
                raise ArithmeticError("Line search stalled")
        w -= step * delta
    raise ArithmeticError("No convergence")


def rank(train, test):
    if {s.page for s in test} & {s.page for s in train}:
        raise ValueError("Overlapping pages")
    a = np.array([s.x for s in train], dtype=float)
    y = np.array([s.bad for s in train], dtype=float)
    b = np.array([s.x for s in test], dtype=float)
    out = {
        "uniform": np.zeros(len(b)),
        "neighbour": b[:, 6],
        "rare": -b[:, 2],
        "changed": b[:, 5],
        "confirmed": b[:, 9],
    }
    for name, width in [("text", 5), ("history", 9), ("full", 11)]:
        out[name] = np.round(fit(a[:, :width], y, b[:, :width]), 10)
    return out


def select(batch, scores):
    """Expected mistakes and extra rows opened, including ties at the cutoff."""
    k = sum(s.x[6] for s in batch)
    if not k:
        return Counter()
    cut = sorted(scores, reverse=True)[k - 1]
    sure = [s for s, t in zip(batch, scores, strict=True) if t > cut]
    tied = [s for s, t in zip(batch, scores, strict=True) if t == cut]
    take = k - len(sure)
    bad = sum(s.bad for s in sure) + Fraction(
        take * sum(s.bad for s in tied), len(tied)
    )
    opened = {(s.page, s.line) for s in sure if not s.opened}
    rest = Counter(
        (s.page, s.line)
        for s in tied
        if not s.opened and (s.page, s.line) not in opened
    )
    new = Fraction(len(opened))
    for n in rest.values():
        new += 1 - Fraction(comb(len(tied) - n, take), comb(len(tied), take))
    return Counter(bad=bad, new_rows=new)


def report(rows):
    pool = list(sites(rows))
    totals = defaultdict(Counter)
    by_fold = {}
    for f in sorted({s.fold for s in pool}):
        train = [s for s in pool if s.fold != f]
        test = [s for s in pool if s.fold == f]
        scores = rank(train, test)
        groups = defaultdict(list)
        for i, s in enumerate(test):
            groups[s.page, s.line].append(i)
        records = {}
        for name, score in scores.items():
            counts = select(test, score)
            within = Counter()
            for ix in groups.values():
                within.update(select([test[i] for i in ix], score[ix]))
            assert within["new_rows"] == 0
            counts["bad_same_rows"] = within["bad"]
            records[name] = numeric(counts)
            totals[name].update(counts)
        by_fold[f] = {
            "n": len(test),
            "bad": sum(s.bad for s in test),
            "budget": sum(s.x[6] for s in test),
            "policies": records,
        }
    return {"folds": by_fold, "totals": {k: numeric(v) for k, v in totals.items()}}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--qwen", type=Path, nargs=3, metavar=("ROOT", "BASE", "LEDGER"))
    args = ap.parse_args()
    data = report(load([p.resolve() for p in args.qwen] if args.qwen else None))
    print(json.dumps(data, indent=2, sort_keys=True))
