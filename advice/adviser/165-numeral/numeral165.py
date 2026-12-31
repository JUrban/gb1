"""Value and risk of asking for the first disputed subscript on Bernays 35."""

import sys
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "164-stability"))
import proof164 as p

q, x = p.q, p.x
TOL = 1e-10
LIMIT = 0.01


class Choice(NamedTuple):
    best: int
    second: int
    pos: int
    gap: float
    tied: bool


def question(scores):
    """Pick a site without access to the answer or source of the ink."""
    first = scores.argmax()
    if np.count_nonzero(scores >= scores[first] - TOL) != 1:
        raise ValueError("ambiguous winner")
    rivals = scores.copy()
    rivals[first] = -np.inf
    high = rivals.max()
    seconds = np.flatnonzero(rivals >= high - TOL)
    second = seconds[0]  # q.PAGES is lexicographically sorted
    j = np.flatnonzero(q.PAGES[first] != q.PAGES[second])[0]
    return Choice(first, second, j, scores[first] - high, len(seconds) > 1)


class Reading(NamedTuple):
    site: Choice
    source: int
    weight: float
    raw: bool
    count: bool
    binary: bool
    numeral: bool
    random: float
    anywhere: bool
    rank: int
    third: bool


def evaluate(scores, key, ids, w):
    """The key wins uniquely iff the answer excludes every equal or higher rival."""
    site = question(scores)
    j = site.pos
    top = q.PAGES[site.best, j]
    (k,) = np.flatnonzero((q.PAGES == key).all(axis=1))
    danger = scores >= scores[k] - TOL
    danger[k] = False
    rivals = q.PAGES[danger]
    same = rivals[:, j] == top
    count = not np.any((rivals[:, j] >= 10) == (key[j] >= 10))
    binary = not np.any(same == (key[j] == top))
    clear = ~np.any(rivals == key, axis=0)
    return Reading(
        site,
        ids[j],
        w,
        k == site.best,
        count,
        binary,
        clear[j],
        clear.mean(),
        clear.any(),
        1 + np.count_nonzero(scores > scores[k] + TOL),
        key[j] not in (top, q.PAGES[site.second, j]),
    )


def scores(image, shift, keep):
    masks = [x.tight(image, b, shift) for b in x.r.boxes()[11:]]
    return x.order(x.r.scores(image, keep, shift), [x.loop(m) for m in masks])


def cases():
    ids = np.arange(14)
    yield "actual", ids, p.REAL, 1.0
    for control in x.c.controls(ids):
        yield "intact", control, q.BASE, 0.5
    for altered, key, w in p.trials():
        yield "changed", altered, key, w


def collect(image, keep):
    samples = list(cases())
    groups = defaultdict(list)
    for shift in x.r.SHIFTS:
        mat = scores(image, shift, keep)
        for name, ids, key, w in samples:
            totals = mat[ids, q.PAGES - 1].sum(axis=1)
            groups[name].append(evaluate(totals, key, ids, w / len(x.r.SHIFTS)))
    return groups


def summary(rows, limit):
    """All figures in pages per hundred within a stratum."""
    w = np.array([r.weight for r in rows])
    w = w * (100 / w.sum())
    raw = np.array([r.raw for r in rows])
    results = np.asarray([r[4:9] for r in rows], dtype=float)
    ask = np.array([r.site.gap <= limit for r in rows])
    totals = w @ np.where(ask[:, None], results, raw[:, None])
    # A flipped reply always excludes the key. Loss vs perfect on each
    # queried donor is exactly its weight of correct binary outcomes.
    source = np.array([r.source for r in rows])
    exposure = np.bincount(source, weights=w * ask * results[:, 1], minlength=14)
    repairs = np.bincount(source, weights=w * ask * (results[:, 1] - raw), minlength=14)
    more = np.bincount(
        source, weights=w * ask * (results[:, 2] - results[:, 1]), minlength=14
    )
    return w @ ask, w @ raw, totals, exposure, repairs, more


def slots(values):
    return {int(i): round(float(v), 4) for i, v in enumerate(values) if v > 1e-9}


def report(rows):
    w = np.array([r.weight for r in rows])
    w *= 100 / w.sum()
    print(
        "tied runner-up, third answer, rank > 2",
        round(w @ [r.site.tied for r in rows], 4),
        round(w @ [r.third for r in rows], 4),
        round(w @ [r.rank > 2 for r in rows], 4),
    )
    for limit in (np.inf, LIMIT):
        asked, raw, totals, exposure, repairs, more = summary(rows, limit)
        print(
            "gap",
            limit,
            "ask, raw, count, binary, numeral, random, anywhere",
            np.r_[asked, raw, totals].round(5),
        )
        print("repairs binary", slots(repairs), "extra by numeral", slots(more))
        if exposure.sum() > 0:
            print(
                "break-even error (%)",
                round(100 * repairs.sum() / exposure.sum(), 4),
                "worst score flipping one source",
                round(totals[1] - exposure.max(), 4),
            )
            print("exposed by source", slots(exposure))


def run():
    image = x.r.mask()
    print("source digits, zero-based", p.REAL)
    for keep in (False, True):
        for name, rows in collect(image, keep).items():
            print("aspect", keep, name)
            report(rows)


if __name__ == "__main__":
    run()
