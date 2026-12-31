"""Compare exception detection and exact restoration using page 40 ink."""

from collections import defaultdict
from functools import cache
from typing import NamedTuple

import cv2
import numpy as np

import tables169 as t

m, q = t.m, t.q
METHODS = ("strict", "one", "both", "proof")


class Reading(NamedTuple):
    page: np.ndarray
    flag: np.ndarray
    tied: np.ndarray


@cache
def paired():
    rows, cut = t.pool()
    return {tuple(row) for row in rows[:cut]}


def totals(ink):
    return q.totals(ink, np.arange(24), t.pool()[0])


def predict(ink, base, ids):
    """Update just the changed contributions. Use the same search on controls."""
    rows, cut = t.pool()
    score = base.copy()
    for dest in np.flatnonzero(ids != np.arange(24)):
        score += (ink[ids[dest]] - ink[dest])[rows[:, dest] - 1]
    top = rows[score[:cut].argmax(axis=0)]
    tie = q.tied(score[:cut])
    best = score.argmax(axis=0)
    unsure = q.tied(score)
    proof, ptie = q.proof(ink[ids])
    outside = np.array([tuple(row) not in paired() for row in proof])
    return (
        Reading(top, np.zeros_like(tie), tie),
        Reading(rows[best], (best >= cut) & ~unsure, unsure),
        Reading(proof, outside & ~ptie, ptie),
    )


def require_both(first, other):
    strict, one, proof = first
    second = other[1]
    use = one.flag & second.flag & (one.page == second.page).all(axis=1)
    both = Reading(
        np.where(use[:, None], one.page, strict.page), use, strict.tied & ~use
    )
    return strict, one, both, proof


def stats(readings, key):
    """A tie gives no credit. Report ties separately."""

    def hits(r):
        return (r.page[:, m.CLEAR] == key[m.CLEAR]) & ~r.tied[:, None]

    raw = hits(readings[0])
    exact = raw.all(axis=1)
    out = []
    for r in readings:
        ok = hits(r)
        full = ok.all(axis=1)
        out.append(
            [
                r.flag.mean(),
                full.mean(),
                (~ok).sum(axis=1).mean(),
                (~exact & full).mean(),
                (exact & ~full).mean(),
                r.tied.mean(),
                (~raw & ok).sum(axis=1).mean(),
                (raw & ~ok).sum(axis=1).mean(),
            ]
        )
    return np.asarray(out)


def run(images, shifts=m.s.SHIFTS):
    trials = list(t.cases())
    results = defaultdict(lambda: np.zeros((len(shifts), 2, len(METHODS), 8)))
    banks = [m.a.galleries(images[39], k) for k in (False, True)]
    for i, sh in enumerate(shifts):
        inputs = [
            m.views(images[40], bank, sh, bool(k))[1] for k, bank in enumerate(banks)
        ]
        bases = [totals(ink) for ink in inputs]
        for trial in trials:
            pair = [
                predict(ink, base, trial.sources)
                for ink, base in zip(inputs, bases, strict=True)
            ]
            for k in (0, 1):
                readings = require_both(pair[k], pair[1 - k])
                results[trial.name][i, k] += trial.weight * stats(readings, trial.key)
    results["all changes"] = np.mean(
        [v for name, v in results.items() if name.startswith("replace")], axis=0
    )
    return results


def report(results):
    print(
        "flag exact mean-errors new-exact lost-exact tie fixed-fractions spoiled-fractions"
    )
    for name, values in results.items():
        print(name)
        for keep in (0, 1):
            for method, v in zip(METHODS, values[:, keep].mean(axis=0), strict=True):
                print(keep, method, *[f"{x:.6f}" for x in v])


if __name__ == "__main__":
    cv2.setNumThreads(1)
    report(run(m.f.d.l.masks()))
