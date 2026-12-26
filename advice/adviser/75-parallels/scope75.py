"""Finite counterchecks for the transformation on 98 and the four distribution pairs.

Hand formalizations. A match can support a proof without fixing the handwriting.
"""

from collections import Counter
from itertools import product


def truth(n):
    return list(product((False, True), repeat=n))


def compare(n):
    counts = Counter()
    for a, b, c in product(truth(n), repeat=3):
        counts["cases"] += 1
        # The schema behind r03. A(y), B(y), C(x) are independent here.
        old = any(a) or all(c) or any(b)
        merged = all(
            any(cx or ay or by for ay, by in zip(a, b, strict=True)) for cx in c
        )
        swapped = any(
            all(cx or ay or by for cx in c) for ay, by in zip(a, b, strict=True)
        )
        wrong = all(
            any(cx or (ay and by) for ay, by in zip(a, b, strict=True)) for cx in c
        )
        counts["schema false"] += not old
        counts["merge error"] += merged != old
        counts["swapped error"] += swapped != old
        counts["and error"] += wrong != old

        # The actual Barbara/Darii context in r02-04, S, M and P arbitrary.
        s, m, p = a, b, c
        smp = list(zip(s, m, p, strict=True))
        r2 = not (
            all(not mi or pi for mi, pi in zip(m, p, strict=True))
            and any(si and mi for si, mi in zip(s, m, strict=True))
        ) or any(si and pi for si, pi in zip(s, p, strict=True))
        r3 = (
            any(mi and not pi for mi, pi in zip(m, p, strict=True))
            or all(not si or not mi for si, mi in zip(s, m, strict=True))
            or any(si and pi for si, pi in zip(s, p, strict=True))
        )
        r4 = all(
            any(
                not sx or not mx or (my and not py) or (sy and py) for sy, my, py in smp
            )
            for sx, mx in zip(s, m, strict=True)
        )
        counts["98 false"] += not r2
        counts["98 error"] += not r2 == r3 == r4
    return counts


def failures(n, sign, op):
    quant = any if sign == "E" else all
    connective = any if op == "|" else all
    out = Counter()
    for a, b in product(truth(n), repeat=2):
        merged = quant(connective(pair) for pair in zip(a, b, strict=True))
        separate = connective([quant(a), quant(b)])
        out["merged only"] += merged and not separate
        out["separate only"] += separate and not merged
    return out


if __name__ == "__main__":
    for n in range(1, 5):
        print(n, dict(compare(n)))
    for sign, op in product("EU", "|&"):
        print(sign, op, "domain 2", dict(failures(2, sign, op)))
