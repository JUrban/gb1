"""An exact algebra of subsets of the positive rationals. No discretization of order."""

import json
from collections import Counter
from fractions import Fraction
from functools import reduce
from itertools import product
from operator import or_

# The five cells are (0,1), {1}, (1,2), {2}, (2,infinity).
ONE = 1
DIAGONAL = 2
BAND = 6
TWO = 7
FULL = 31
ALL = range(FULL + 1)
RULES = ("inhabited", "proper", "downward", "no_maximum")


def cell(x, y):
    if x <= 0 or y <= 0:
        raise ValueError("positive arguments required")
    return 1 << ((x >= y) + (x > y) + (x >= y + y) + (x > y + y))


def passes(r):
    # Every interval cell is open at the top. Only singleton cells can end a set.
    if r not in ALL:
        raise ValueError("unknown region")
    return {
        "inhabited": bool(r),
        "proper": r != FULL,
        "downward": not (r & (r + 1)),
        "no_maximum": r.bit_length() not in (2, 4),
    }


def allowed(drop=None):
    if drop is not None and drop not in RULES:
        raise ValueError("unknown requirement")
    return {r for r in ALL if all(ok for name, ok in passes(r).items() if name != drop)}


def union(choices, domain=ALL):
    return reduce(or_, set(choices).intersection(domain), 0)


def outcomes(domain):
    """Fix P on cuts (just C1), vary it independently on all other relations."""
    counts = Counter({union([ONE], domain): 1})
    for r in sorted(set(ALL) - allowed()):
        new = counts.copy()
        for previous, n in counts.items():
            new[previous | union([r], domain)] += n
        counts = new
    return counts


def constraints():
    result = {}
    for label, domain in [("all_four", allowed()), ("no_restriction", ALL)] + [
        ("omit_" + k, allowed(k)) for k in RULES
    ]:
        counts = outcomes(domain)
        result[label] = {
            "eligible": len(domain),
            "distinct_unions": len(counts),
            "unchanged": counts[ONE],
            "other_cut": counts[TWO],
            "not_a_cut": sum(n for r, n in counts.items() if r not in allowed()),
        }
    return result


def compare(limit=24):
    # Finite point tests only. Fixed arithmetic thresholds do not depend on the grid.
    grid = list(product(range(1, limit + 1), repeat=2))
    for x, y in grid:
        bit = cell(x, y)
        if bit != cell(3 * x, 3 * y):
            raise ValueError("scale changed")
        for r, truth in [
            (ONE, x < y),
            (BAND, y <= x < y + y),
            (TWO, x < y + y),
            (DIAGONAL, x == y),
        ]:
            if bool(bit & r) != truth:
                raise ValueError("arithmetic translation")

    def same(r, expr):
        return all(bool(r & cell(x, y)) == expr(x, y) for x, y in grid)

    base = {r for r in ALL if same(r, lambda x, y: x < y)}
    extra = {r for r in ALL if same(r, lambda x, y: y <= x < y + y)}
    eq = {r for r in ALL if same(r, lambda x, y: x == y)}
    if (base, extra, eq) != ({ONE}, {BAND}, {DIAGONAL}):
        raise ValueError("not enough cell witnesses")
    return {
        "points": len(grid),
        "distinct_cells": len({cell(x, y) for x, y in grid}),
        "delta_in_domain": DIAGONAL in allowed(),
        "selectors": {
            k: {"short": union(p), "long": union(p, allowed())}
            for k, p in [
                ("base", base),
                ("plus_band", base | extra),
                ("plus_equal", base | eq),
            ]
        },
    }


def approximants(limit=24):
    """If q in [1,2), choose a rational 1<a<2 with q<=a. The selected relation is t<=a."""
    checked = 0
    for x, y in product(range(1, limit + 1), repeat=2):
        q = Fraction(x, y)
        if 1 <= q < 2:
            a = (q + 2) / 2
            if not (1 < a < 2 and q <= a):
                raise ValueError("missing witness")
            checked += 1
    return checked


def quantifiers(limit=24):
    # Sample outer integers and include explicit inner witnesses or counterexamples.
    # An equal bound on x and y would incorrectly reject all_y_exists_x at b>1.
    if limit < 3:
        raise ValueError("insufficient outer range for these four examples")
    outer = range(1, limit + 1)
    result = {}
    for b in map(Fraction, ("1/2", "1", "2", "7/3")):
        # For a given x, y=1 maximizes x/y. y=floor(x/b)+1 gives x/y < b.
        def by_x(x, b=b):
            return [Fraction(x, y) >= b for y in (1, x // b + 1)]

        # For a given y, x=1 minimizes x/y. x=floor(by)+1 gives x/y > b.
        def by_y(y, b=b):
            return [Fraction(x, y) >= b for x in (1, int(b * y) + 1)]

        result[str(b)] = {
            "exists_x_exists_y": any(any(by_x(x)) for x in outer),
            "all_x_all_y": all(all(by_x(x)) for x in outer),
            "all_x_exists_y": all(any(by_x(x)) for x in outer),
            "exists_x_all_y": any(all(by_x(x)) for x in outer),
            "all_y_exists_x": all(any(by_y(y)) for y in outer),
            "exists_y_all_x": any(all(by_y(y)) for y in outer),
        }
    return result


def report():
    return {
        "predicates": constraints(),
        "selector_checks": compare(),
        "infinite_family_spot_checks": approximants(),
        "outside": quantifiers(),
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
