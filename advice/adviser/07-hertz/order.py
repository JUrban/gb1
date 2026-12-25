"""Explain the valuation on pp. 86–87. Check strict partial orders, not shorthand."""

from collections import Counter
from itertools import product


def test(k):
    # Forbid the diagonal. Each bit chooses one directed off-diagonal edge.
    edges = [(i, j) for i in range(k) for j in range(k) if i != j]
    counts = Counter()
    for mask in range(1 << len(edges)):
        r = {pair for i, pair in enumerate(edges) if mask & (1 << i)}
        if any((x, z) not in r for x, y in r for j, z in r if j == y):
            continue
        counts["strict"] += 1
        assert set(range(k)) - {x for x, y in r}  # some row is zero
        # The initial segment chosen so far is 0<1<...<t-1.
        for t in range(1, k + 1):
            if t > 1 and (t - 2, t - 1) not in r:
                break
            assert not any((t - 1, i) in r for i in range(t))
            for s in range(k):
                if (t - 1, s) in r:
                    counts["extensions"] += 1
                    assert s >= t and all((s, i) not in r for i in range(t))
    print(
        f"k={k}: {counts['strict']} strict partial orders, {counts['extensions']} extensions checked"
    )


def overwrite():
    # The usual transitivity clause has one intermediate vertex. Changing 13 to 23
    # instead yields 23,32 -> 12. This is still valid for strict partial orders.
    for i in (1, 2):
        bad = []
        for vals in product((False, True), repeat=9):

            def y(u, v, vals=vals):
                return vals[3 * (u - 1) + v - 1]

            if any(
                y(u, v) and y(v, w) and not y(u, w)
                for u, v, w in product((1, 2, 3), repeat=3)
            ):
                continue
            if y(i, 3) and y(3, 2) and not y(1, 2):
                bad.append(vals)
        print(
            f"86.05 first index {i}: fails on {len(bad)} transitive relations if loops allowed"
        )
        assert bool(bad) == (i == 2)


if __name__ == "__main__":
    for n in range(1, 5):
        test(n)
    overwrite()
