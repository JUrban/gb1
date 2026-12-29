"""Exact search, reviewer cost and a photograph-label permutation control."""

from collections import Counter

import numpy as np

from ink137 import overlap, photos, similarities
from proof137 import ORDERS, ROWS, STEPS, legal, possible, previous, reference, reveal


def matches(a, b):
    return sum(x == y for x, y in zip(a, b, strict=True))


def assign(matrix, orders=None):
    if orders is None:
        return tuple(map(int, matrix.argmax(axis=1)))
    choices = list(orders)
    values = matrix[np.arange(7), np.array(choices)].sum(axis=1)
    return choices[int(np.argmax(values))]


def score():
    rules, start, goal = previous()
    images = photos()
    scores = similarities(images)
    rows = reference()
    if rows != reference("f") or rows[3] != start or rows[17] != goal:
        raise ValueError("check archive")
    truth = tuple(rules.index(rows[k]) for k in ROWS)
    targets = tuple(frozenset(rows[i][0]) for i in STEPS[:-1])
    print("Reference by consequent", "".join(rules[i][1] for i in truth))
    for i, counts in overlap(images[44]).items():
        print("Adjacent", i, i + 1, *counts[:3], round(counts[3], 4))
    for i in (13, 16):
        print("Hide", i, possible({k: v for k, v in rows.items() if k != i}, i))
    for serial in (False, True):
        pool = legal(rules, start, goal, serial)
        if truth not in pool:
            raise ValueError("no matching proof")
        print("Sequential" if serial else "Simultaneous", len(pool))
        blank = assign(np.zeros((7, 7)), pool)
        print(
            "No ink, source order ties",
            "".join(rules[i][1] for i in blank),
            matches(blank, truth),
        )
        print("Choices at each slot", [len({q[i] for q in pool}) for i in range(7)])
        print(
            "Intermediate possibilities",
            [sorted({"".join(sorted(t[i])) for t in pool.values()}) for i in range(3)],
        )
        for name, matrix in scores.items():
            guesses = [assign(matrix, orders) for orders in (None, ORDERS, pool)]
            print(
                name,
                "independent, once, proof (consequents and correct uses), intermediate sets",
                *(
                    ("".join(rules[i][1] for i in a), matches(a, truth))
                    for a in guesses
                ),
                matches(pool[guesses[-1]][:3], targets),
            )
        dist = Counter(
            matches(assign(scores["both"][:, perm], pool), truth) for perm in ORDERS
        )
        print("Shuffled source labels", sorted(dist.items()))
        print("Active", reveal(pool, truth), "Top down", reveal(pool, truth, range(7)))
        random = Counter(len(reveal(pool, truth, perm)) for perm in ORDERS)
        print(
            "Random",
            sorted(random.items()),
            "mean",
            sum(k * v for k, v in random.items()) / len(ORDERS),
        )


if __name__ == "__main__":
    score()
