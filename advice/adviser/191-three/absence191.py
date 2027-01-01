"""Use the absence of 3 in another passage to name roles, never its exact digits."""

from collections import Counter
from itertools import combinations, product

import numpy as np

import three191 as t

PANELS = {"83.09": ((83, 9),), "86.10-11": ((86, 10), (86, 11)), "93.05": ((93, 5),)}


def split(boxes, row):
    panels = {
        name: tuple(i for i, b in enumerate(boxes) if (b.page, b.row) in rows)
        for name, rows in PANELS.items()
    }
    outside = set().union(*panels.values())
    ids = (
        tuple(i for i in t.targets(boxes, row) if i not in outside) if row != 9 else ()
    )
    return panels, ids


def preferences(sim, roles):
    """For each unnamed digit in the contrast passage, one vote or a pass."""
    scores = np.column_stack([sim[:, roles == k].mean(1) for k in range(3)])
    best = scores >= scores.max(1, keepdims=True) - t.TOL
    return (best & (best.sum(1, keepdims=True) == 1)).reshape(-1, 2, 3)


def decide(votes, reference, roles):
    counts = votes.sum((0, 1))
    allowed = [name for name in t.PERMS if counts[name.index("3")] == counts.min()]
    name, gap = t.assign(reference, roles, allowed)
    return tuple(map(int, counts)), name, gap


def read(sim, roles, sides, name):
    if name is None:
        return np.zeros((len(sim) // 2, 2), dtype=int)
    return t.predict(t.transfer(sim, roles, sides, name, "pool"))


def run(data, row, cut):
    boxes, cuts, one, twos, _ = data
    panels, ids = split(boxes, row)
    masks, roles, sides = t.examples(cuts, t.group(boxes, row), cut, row == 5)
    ref = t.cosine(masks, [one, twos[t.loc.FIXED]])
    base = t.assign(ref, roles)[0]
    votes = {
        k: preferences(t.cosine(t.halves(cuts, j, cut), masks), roles)
        for k, j in panels.items()
    }
    choices = {k: decide(v, ref, roles) for k, v in votes.items()}
    predictions = {}
    if ids:
        sim = t.cosine(t.halves(cuts, ids, cut), masks)
        predictions = {n: read(sim, roles, sides, n) for n in t.PERMS}
    return ids, roles, ref, base, votes, choices, predictions


def report(data):
    boxes = data[0]
    print(
        "source split panel votes-a/b/c name gap pairs threes false control-pairs extra-23 first-four"
    )
    for row, cut in product((4, 5, 9), t.CUTS):
        ids, roles, ref, base, votes, choices, predictions = run(data, row, cut)
        for k, (counts, n, gap) in {"none": ((), base, 0), **choices}.items():
            print(row, cut, k, counts, n, round(gap, 5), end=" ")
            if ids:
                calls = predictions[n] if n else np.zeros((len(ids), 2), int)
                print(
                    *t.correct(boxes, ids, calls),
                    *["".join(map(str, p)) for p in calls[:4]],
                )
            else:
                print()
        if cut == 0 and ids:
            full = votes["83.09"]
            for size in range(1, len(full) + 1):
                count = Counter()
                ties = 0
                for ix in combinations(range(len(full)), size):
                    totals, n, _ = decide(full[list(ix)], ref, roles)
                    count[n] += 1
                    ties += totals.count(min(totals)) > 1
                print("subset", row, size, "tied", ties, "names", dict(count))


if __name__ == "__main__":
    report(t.inputs())
