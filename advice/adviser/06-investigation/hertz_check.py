"""Finite consistency check of one interpretation of the argument on pp. 38–39.
This checks implications, not manuscript readings. Run as python hertz_check.py.
"""


def families(n):
    down = [(frozenset({k + 1}), k) for k in range(1, n)]
    direct = [(frozenset({0}), k) for k in range(1, n + 1)]
    prefix = [(frozenset(range(k)), k) for k in range(1, n + 1)]
    return down, direct, prefix


def satisfies(points, rule):
    antecedent, conclusion = rule
    return not antecedent <= points or conclusion in points


def violations(points, rules):
    return [z for z in rules if not satisfies(points, z)]


def verify(n):
    down, direct, prefix = families(n)
    num = 0
    for bitset in range(2 ** (n + 1)):
        pts = frozenset(i for i in range(n + 1) if bitset >> i & 1)
        assert bool(violations(pts, down + direct)) == bool(
            violations(pts, down + prefix)
        )
        num += 1
    for u in prefix + down:
        assert violations(u[0], prefix + down) == [u]
    return num


if __name__ == "__main__":
    total = sum(verify(n) for n in range(2, 13))
    print(
        f"Every assignment for n = 2 through 12 checked ({total} assignments). Equivalent families. Every rule in the prefix version independently falsifiable."
    )
    down, _, prefix = families(9)
    pts = frozenset(range(5))
    for k, rule in enumerate(prefix, 1):
        why = (
            "conclusion true"
            if k in pts
            else "antecedent false"
            if not rule[0] <= pts
            else "COUNTEREXAMPLE"
        )
        print(f"k={k}: {why}")
    print("All downward implications hold:", not violations(pts, down))
