"""Move the initial window too. Compare one crop to a cross around that crop."""

from collections import Counter
from itertools import product

import cv2
import numpy as np

import stability171 as z

a, s, h, m = z.a, z.s, z.h, z.m
CROSS = ((0, 0), (0, 2), (0, -2), (-2, 0), (2, 0))


def windows(shift):
    x, y = shift
    return [(x + i, y + j) for i, j in CROSS]


def votes(page35, page40):
    """Only the 14 source marks at issue. The shifted checks stay above the denominators."""
    refs = [s.x.tight(page35, s.x.r.boxes()[j], (0, 0)) for j in (0, 2)]
    slots = np.r_[h.QUARTERS, h.HALVES, a.DONORS]
    offsets = sorted({p for shift in s.SHIFTS for p in windows(shift)})
    boxes = m.boxes()
    keys = list(product(slots, offsets))
    masks = []
    for j, sh in keys:
        if boxes[j][3] + sh[1] > boxes[j + 24][1] - 2:
            raise ValueError("check would reach denominator window")
        masks.append(s.views(page40, boxes[j], sh)[0][1])
    choices = z.multiple(masks, refs, np.array([1, 3]))
    return dict(zip(keys, choices, strict=True))


def compare(page35, page39, page40):
    decisions = votes(page35, page40)
    bank = m.a.galleries(page39, False)
    totals = Counter()
    for sh in s.SHIFTS:
        ink = m.views(page40, bank, sh, False)[1]
        for trials in a.cases():
            pred = a.proposals(ink, np.stack([row[-1] for row in trials]))
            for (kind, i, j, _), mask in zip(trials, pred, strict=True):
                yes = [decisions[i, w] == decisions[j, w] == 1 for w in windows(sh)]
                totals[kind, i, j] += int(mask[:, 2].sum()) * np.array(
                    [1, yes[0], all(yes)]
                )
    return totals


if __name__ == "__main__":
    cv2.setNumThreads(1)
    result = compare(*a.images())
    print("specific claim, single, cross")
    for kind in ("intact", "reverse", "replace"):
        rows = np.array([v for (group, i, j), v in result.items() if group == kind])
        print(kind, rows.sum(axis=0), "range", rows.min(axis=0), rows.max(axis=0))
    for donor in a.DONORS:
        print("from", donor + 1, sum(result["replace", i, donor] for i in h.QUARTERS))
