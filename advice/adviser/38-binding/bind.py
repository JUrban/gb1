"""Small semantic witnesses for alternative readings of the higher-order examples."""

import itertools
import json


def implies(a, b):
    return not a or b


def generalise():
    failures = []
    # Enumerate unary Boolean contexts C and B, using A as the free argument.
    functions = list(itertools.product((False, True), repeat=2))
    for c, b in itertools.product(functions, repeat=2):
        before = all(implies(c[i], b[i]) for i in range(2))
        after = all(implies(c[i], all(b)) for i in range(2))
        if before and not after:
            failures.append([c, b])
    return {
        "cases": 16,
        "failures": failures,
        "constant_antecedent_failures": sum(c[0] == c[1] for c, b in failures),
    }


def distribution(n):
    rows = list(itertools.product((False, True), repeat=n))
    out = {}
    for q in (all, any):
        for op in (all, any):
            diffs = []
            for a, b in itertools.product(rows, repeat=2):
                lhs = q(op(pair) for pair in zip(a, b, strict=True))
                rhs = op([q(a), q(b)])
                if lhs != rhs:
                    diffs.append([a, b])
            out[q.__name__ + "_" + op.__name__] = {
                "disagreements": len(diffs),
                "example": next(iter(diffs), None),
            }
    return {"domain": n, "cases": len(rows) ** 2, "rules": out}


def order(n):
    # Rows are the 2**n predicates on n elements. Test every Boolean matrix for n<=2.
    count = bad = alternate = 0
    for bits in itertools.product((False, True), repeat=n * 2**n):
        mat = [bits[i : i + n] for i in range(0, len(bits), n)]
        count += 1
        by_x = list(zip(*mat, strict=True))
        bad += all(map(all, mat)) != all(map(all, by_x))
        alternate += all(map(any, mat)) != any(map(all, by_x))
    return {
        "individuals": n,
        "predicates": 2**n,
        "matrices": count,
        "two_universals": bad,
        "universal_then_existential_vs_reversed": alternate,
    }


def equality(n, family):
    def leq(a, b):
        return all(not p[a] or p[b] for p in family)

    pairs = [(a, b) for a, b in itertools.product(range(n), repeat=2) if leq(a, b)]
    return {
        "pairs": pairs,
        "extra": [[a, b] for a, b in pairs if a != b],
        "failure_of_symmetry": [[a, b] for a, b in pairs if not leq(b, a)],
    }


def families(n):
    domain = range(n)
    sets = {
        "full": list(itertools.product((False, True), repeat=n)),
        "singletons": [tuple(x == a for x in domain) for a in domain],
        "constants": [(False,) * n, (True,) * n],
        "one_test": [tuple(x == 0 for x in domain)],
    }
    return {tag: equality(n, f) for tag, f in sets.items()}


def least(n, edges, zero=0):
    closed = [
        p
        for p in itertools.product((False, True), repeat=n)
        if p[zero] and all(not p[a] or p[b] for a, b in edges)
    ]
    meet = {i for i in range(n) if all(p[i] for p in closed)}
    reachable = {zero}
    while True:
        step = reachable | {b for a, b in edges if a in reachable}
        if step == reachable:
            break
        reachable = step
    if meet != reachable:
        raise ValueError("the two definitions differ")
    return {"closed_sets_with_zero": len(closed), "Z": sorted(meet)}


def report():
    edges = list(itertools.product(range(3), repeat=2))
    for bits in itertools.product((False, True), repeat=len(edges)):
        least(3, [e for e, on in zip(edges, bits, strict=True) if on])
    return {
        "generalisation": generalise(),
        "distribution": distribution(2),
        "order": order(2),
        "equality": families(3),
        "reachability_relations_checked": 2 ** len(edges),
        "example_0_to_1_to_2": least(4, [(0, 1), (1, 2)]),
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
