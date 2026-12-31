"""Screen the 171 proposal using independent evidence for a denominator of 8."""

from collections import Counter
from itertools import product

import cv2
import numpy as np

import hidden172 as x

h, m, o = x.h, x.m, x.o
s = o.s
DONORS = m.CLEAR[h.KEY[m.CLEAR] >= 4]
SLOTS = np.r_[h.QUARTERS, DONORS]


def trials():
    """Use the same background for each order. Add both orders of replacements."""
    for i, j in h.FOLDS:
        original = h.sources((i, j))[-2]
        group = []
        choices = [j]
        if j == h.PAIR[1]:
            choices.extend(DONORS[h.KEY[DONORS] > 4])
        for donor in choices:
            for reverse in (False, True):
                ids = original.copy()
                ids[12] = donor
                if reverse:
                    ids[[11, 12]] = ids[[12, 11]]
                if not h.t.valid(h.KEY[ids]):
                    raise ValueError("invalid simulated proof")
                group.append((i, donor, reverse, ids))
        yield group


def bottom(crops, refs):
    """Ask only whether a 2 or 4 beats 8. Pass on disagreement or a tie."""

    def features(masks, keep):
        return np.stack([s.r.descriptor(mask, keep) for mask in masks])

    yes = []
    for keep in (False, True):
        scores = features(crops, keep) @ features(refs, keep).T
        yes.append(scores[:, :2].max(axis=1) > scores[:, 2] + h.q.TOL)
    return yes[0] & yes[1]


def checks(page35, page40):
    boxes = m.boxes()
    refs = [s.x.tight(page35, b, (0, 0)) for b in s.x.r.boxes()[:8]]
    shifts = sorted({w for shift in s.SHIFTS for w in o.windows(shift)})
    keys = list(product(SLOTS, shifts))
    if any(boxes[j][3] + dy > boxes[j + 24][1] - 2 for j, (_, dy) in keys):
        raise ValueError("overlap between checks")
    crops = [s.views(page40, boxes[j], sh)[0][1] for j, sh in keys]
    labels = o.z.multiple(crops, [refs[0], refs[2]], np.array([1, 3]))
    top = dict(zip(keys, labels, strict=True))
    answers = {}
    for sh in s.SHIFTS:
        masks = [s.views(page40, boxes[j + 24], sh)[0][1] for j in SLOTS]
        allowed = bottom(masks, [refs[1], refs[3], refs[7]])
        for j, ok in zip(SLOTS, allowed, strict=True):
            ones = all(top[j, w] == 1 for w in o.windows(sh))
            answers[j, sh] = (ones, bool(ok))
    return answers


def run(page35, page39, page40):
    checks_by_mark = checks(page35, page40)
    bank = m.a.galleries(page39, False)
    results = Counter()
    batches = list(trials())
    for sh in s.SHIFTS:
        ink = m.views(page40, bank, sh, False)[1]
        for group in batches:
            tables = np.stack([row[-1] for row in group])
            claims = o.a.proposals(ink, tables)[:, :, 2].sum(axis=1)
            for (i, j, rev, _), count in zip(group, claims, strict=True):
                top_i, low_i = checks_by_mark[i, sh]
                top_j, low_j = checks_by_mark[j, sh]
                top, allow = top_i and top_j, low_i and low_j
                results[i, j, rev] += np.array(
                    [allow, top, count, count * top, count * top * allow]
                )
    return results, checks_by_mark


def report(results, answers):
    print(
        "Per mark in 25 placements. Position, eighths, top admits 1, bottom excludes 8"
    )
    for j in SLOTS:
        print(j + 1, h.KEY[j], *np.sum([answers[j, sh] for sh in s.SHIFTS], axis=0))
    print(
        "By value and order. Bottom, top (placements), proposed, with top, with both (settings)"
    )
    for value, rev in product(range(4, 8), (False, True)):
        rows = np.stack(
            [v for (_, j, r), v in results.items() if h.KEY[j] == value and r == rev]
        )
        passing = rows[:, 0] >= 24 if value in (4, 6) else rows[:, 0] <= 1
        print(
            value,
            "reversed" if rev else "direct",
            len(rows),
            rows.sum(axis=0),
            "range",
            rows.min(axis=0),
            rows.max(axis=0),
            "bottom passes",
            passing.sum(),
        )


if __name__ == "__main__":
    cv2.setNumThreads(1)
    report(*run(*o.a.images()))
