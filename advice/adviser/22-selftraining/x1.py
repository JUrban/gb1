"""Recompute paired summaries from the published December 25 X1 table. No key required."""

import json
from itertools import product
from math import sqrt

BLOCKS = (12, 13, 14, 16, 20, 21, 78, 90, 91, 104)
C = (296, 67, 117, 43, 78, 48, 24, 29, 31, 44)
X = (282, 62, 118, 36, 83, 44, 24, 29, 26, 43)
LC = (160, 67, 91, 40, 73, 44, 20, 29, 31, 44)
LX = (132, 62, 89, 32, 78, 39, 20, 29, 26, 43)


def blocks(a, b):
    d = [x - y for x, y in zip(a, b, strict=True)]
    swaps = [
        sum(x * y for x, y in zip(d, s, strict=True))
        for s in product((-1, 1), repeat=len(d))
    ]
    return {
        "control": sum(a),
        "adapted": sum(b),
        "gain": sum(d),
        "by_block": d,
        "leave_one_out": [sum(d) - x for x in d],
        "swaps_at_least_as_extreme": sum(abs(u) >= abs(sum(d)) for u in swaps),
        "all_swaps": len(swaps),
    }


def contrast(n, won, lost):
    shift = (won - lost) / n
    var = ((won + lost) / n - shift**2) / (n - 1)
    return shift, var


def summary(*args):
    m, v = contrast(*args)
    return {
        "found_change_pp": round(m * 100, 2),
        "paired_SE_pp_if_independent": round(sqrt(v) * 100, 2),
    }


if __name__ == "__main__":
    assert sum(C) == 777 and sum(X) == 747 and sum(LC) == 599 and sum(LX) == 550
    a, va = contrast(1016, 58, 26)
    b, vb = contrast(404, 29, 29)
    print(
        json.dumps(
            {
                "blocks": BLOCKS,
                "first": blocks(C, X),
                "layout": blocks(LC, LX),
                "layout_seen": summary(1016, 58, 26),
                "layout_absent": summary(404, 29, 29),
                "difference_pp": round((a - b) * 100, 2),
                "difference_SE_pp_if_independent": round(sqrt(va + vb) * 100, 2),
                "first_absent": summary(404, 30, 23),
            },
            indent=2,
        )
    )
