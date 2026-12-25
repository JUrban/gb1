"""Check both routes on page 77 on all 256 two-element interpretations."""

import json
from collections import Counter
from itertools import permutations, product

DOMAIN = (0, 1)


def at(p, x, y):
    return bool(p & (1 << (2 * x + y)))


def original(b, c):
    return not all(any(at(b, x, y) for y in DOMAIN) for x in DOMAIN) or any(
        all(at(c, u, z) for z in DOMAIN) for u in DOMAIN
    )


def prenex(order, b, c):
    def walk(i, values):
        if i == 4:
            x, y, u, z = [values[v] for v in "xyuz"]
            return not at(b, x, y) or at(c, u, z)
        v = order[i]
        q = any if v in "xu" else all
        return q(walk(i + 1, {**values, v: t}) for t in DOMAIN)

    return walk(0, {})


def shared(b, c, operator):
    def formula(x, y, z):
        left = not at(b, x, y)
        right = at(c, x, z)
        if operator == "or":
            return left or right
        if operator == "arrow":
            return not left or right
        if operator == "and":
            return left and right
        raise ValueError(operator)

    return any(
        all(formula(x, y, z) for y, z in product(DOMAIN, repeat=2)) for x in DOMAIN
    )


def check():
    orders = ["".join(p) for p in permutations("xyuz")]
    out = {}
    for name in orders + ["or", "arrow", "and"]:
        diff = Counter()
        first = None
        for b, c in product(range(16), repeat=2):
            expect = original(b, c)
            actual = prenex(name, b, c) if name in orders else shared(b, c, name)
            if actual != expect:
                diff["lost" if expect else "added"] += 1
                if first is None:
                    first = {"b": b, "c": c, "expected": expect, "actual": actual}
        out[name] = {"errors": sum(diff.values()), "kinds": dict(diff), "first": first}
    return out


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
