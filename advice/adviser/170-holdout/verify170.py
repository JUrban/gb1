"""Audit the square order result by moving ink against a fixed strict search."""

from collections import Counter

import cv2
import numpy as np

import hold170 as h

m = h.m


def check(ink, ids, key):
    # Score strict readings directly against all three possible input orders.
    strict = h.q.linked()[1]
    orders = np.tile(np.arange(24), (3, 1))
    orders[1, 11:13] = [12, 11]
    orders[2, 16:18] = [17, 16]
    scores = np.vstack([h.q.totals(ink, ids[p], strict) for p in orders])
    if h.q.tied(scores).any():
        raise ValueError("tied maximum")
    which, row = np.divmod(scores.argmax(axis=0), len(strict))
    pred = np.take_along_axis(strict[row], orders[which], axis=1)
    exact = (pred[:, m.CLEAR] == key[m.CLEAR]).all(axis=1)
    return np.r_[np.bincount(which, minlength=3), exact.sum()]


def run(images):
    bank = m.a.galleries(images[39], False)
    sums = Counter()
    controls = [c for c in h.t.cases() if c.name.startswith(("replace", "control"))]
    local = Counter()
    for shift in m.s.SHIFTS:
        ink = m.views(images[40], bank, shift, False)[1]
        for i, j in h.FOLDS:
            # Easier two-choice question. Supply both values and the location.
            delta = (ink[i, 1] + ink[j, 3]) - (ink[i, 3] + ink[j, 1])
            local.update(
                np.sign(np.where(abs(delta) <= h.q.TOL, 0, delta)).astype(int).tolist()
            )
            ids = np.arange(24)
            ids[[i, 11]] = ids[[11, i]]
            ids[[j, 12]] = ids[[12, j]]
            for name in ("intact", "reversal"):
                sums[name] += check(ink, ids, h.KEY[ids])
                ids[[11, 12]] = ids[[12, 11]]
        for case in controls:
            sums[case.name] += case.weight * check(ink, case.sources, case.key)
    print("Local choice with both values given (+1 correct)", local)
    print("strict, first reversal, second reversal, exact (zero cutoff)")
    for name, values in sums.items():
        print(name, values)


if __name__ == "__main__":
    cv2.setNumThreads(1)
    run(m.f.d.l.masks())
