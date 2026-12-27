"""Transfer the frozen handwriting checks to a recorded disagreement at 123 r10."""

from collections import Counter
from itertools import product

from positions81 import CENTERS, TRANSFER
from signs81 import BASE, METRICS, classify, describe, load

ORIGIN123 = 124, 980


def evaluate(p122, p123):
    trials = {}
    for setting in product((-0.2, 0, 0.2), (-3, 0, 3), (-3, 0, 3)):
        refs = {k: describe(p122, k, *setting) for k in CENTERS if CENTERS[k][2]}
        trials[setting] = {}
        for k in TRANSFER:
            query = describe(p123, k, *setting, TRANSFER, ORIGIN123)
            trials[setting][k] = (query[0], classify(refs, query, None))
    return trials


def report(trials):
    print("row role photo_note height base_calls", *METRICS)
    for k, (_, _, label) in TRANSFER.items():
        print(*k, label, *trials[BASE][k])
    for i, name in enumerate(METRICS):
        matches = {}
        readings = {}
        for s, data in trials.items():
            matches[s] = sum(data[k][1][i] == TRANSFER[k][2] for k in TRANSFER)
            readings[s] = "".join(data[10, k][1][i] for k in ("Ba", "Bb"))
        print(
            name,
            f"base {matches[BASE]}/{len(TRANSFER)}",
            "range",
            min(matches.values()),
            max(matches.values()),
            "B",
            readings[BASE],
            sorted(Counter(readings.values()).items()),
        )


def relation_pairs(n):
    # Bit i*n+j is membership of (i,j). A(x,y) iff B(x,y) or B(y,x) or B(x,x), separately.
    relations = range(1 << (n * n))

    def converse(b):
        return sum(
            ((b >> (j * n + i)) & 1) << (i * n + j)
            for i, j in product(range(n), repeat=2)
        )

    reverse = [converse(b) for b in relations]
    diagonal = [
        sum(
            ((b >> (i * n + i)) & 1) << (i * n + j)
            for i, j in product(range(n), repeat=2)
        )
        for b in relations
    ]
    same = {(a, b) for a, b in product(relations, repeat=2) if a == b}
    flipped = {(a, b) for a, b in product(relations, repeat=2) if a == reverse[b]}
    repeated = {(a, b) for a, b in product(relations, repeat=2) if a == diagonal[b]}
    assert len(same) == len(flipped) == len(repeated) == len(relations)
    assert len(same & flipped) == 2 ** (n * (n + 1) // 2)
    assert len(same & flipped & repeated) == 2
    return same, flipped, repeated


if __name__ == "__main__":
    report(evaluate(load()[0], load(123)[0]))
    print(
        "n all_pairs Bxy Byx Bxx xy_and_yx all_three smallest_xy_not_yx smallest_yx_not_xy"
    )
    for size in (1, 2, 3):
        eq, rev, rep = relation_pairs(size)
        print(
            size,
            2 ** (2 * size * size),
            len(eq),
            len(rev),
            len(rep),
            len(eq & rev),
            len(eq & rev & rep),
            min(eq - rev, default="-"),
            min(rev - eq, default="-"),
        )
