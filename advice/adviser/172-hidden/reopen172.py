"""After the main trial, test whether a unique pair follows from the chosen context."""

from collections import Counter
from functools import cache
from itertools import product

import cv2
import numpy as np

import hidden172 as x

h, m, q = x.h, x.m, x.q


@cache
def open_pair(context):
    """Keep every other chosen fraction fixed, including the two ungraded ones."""
    row = np.empty(24, dtype=int)
    row[h.REST] = context
    pairs = set()
    for pair in product(range(1, 8), repeat=2):
        row[x.PAIR] = pair
        if h.t.valid(row):
            pairs.add(pair)
    return frozenset(pairs)


def compare(visible, rows):
    scores = sum(ink[rows[:, j] - 1] for ink, j in zip(visible, x.VISIBLE, strict=True))
    for best in (scores >= scores.max(axis=0) - q.TOL).T:
        winners = rows[best]
        before = x.pair_set(winners[:, x.PAIR])
        after = frozenset().union(*(open_pair(tuple(row[h.REST])) for row in winners))
        if not before <= after:
            raise ValueError("lost a valid completion")
        changed = tuple(
            sorted(
                {
                    tuple((x.VISIBLE[row[x.VISIBLE] != h.KEY[x.VISIBLE]] + 1).tolist())
                    for row in winners
                }
            )
        )
        yield before, after, changed


def trace(pages):
    bank = m.a.galleries(pages[39], False)
    counts = Counter()
    for shift in m.s.SHIFTS:
        visible = x.scores(pages[40], bank, shift)
        for name, rows in x.pools():
            if name != "strict":
                for before, after, changed in compare(visible, rows):
                    counts[name, len(before), changed, after] += 1
    return counts


if __name__ == "__main__":
    cv2.setNumThreads(1)
    print(
        "model, number of original pairs, visible differences, reopened pairs in eighths, count"
    )
    for (name, n, changed, pairs), count in trace(m.f.d.l.masks()).most_common():
        print(name, n, changed, sorted(pairs), count)
