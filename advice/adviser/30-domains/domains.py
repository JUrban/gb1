"""Finite models for Bernays 82, 84 and 101. No training or reference text as input."""

import json
from itertools import product

import numpy as np


def unary(n):
    return list(product((False, True), repeat=n))


def line7(a, i, neg=(0, 1)):
    return all(v ^ neg[0] for v in a) or (a[i] ^ neg[1])


def line10(a, b, neg=(0, 1, 0, 1, 1)):
    s, t, u, v, w = neg
    return (
        all(x ^ s for x in a)
        or all((x ^ t) or (y ^ u) for x, y in zip(a, b, strict=True))
        or all((x ^ v) or (y ^ w) for x, y in zip(a, b, strict=True))
    )


def line84(a, b):
    # The two existential quantifiers are independent.
    return not (
        any(x and y for x, y in zip(a, b, strict=True))
        and any(x and not y for x, y in zip(a, b, strict=True))
    ) or all(a)


def unary_tables():
    counts = {}
    for n in range(1, 5):
        interpretations = unary(n)
        pairs = list(product(interpretations, repeat=2))
        iso = lambda a, b: line10(a, b) == line84(a, b)
        assert all(iso(a, b) for a, b in pairs)
        counts[n] = {
            "82.07_false_per_named_individual": sum(
                not line7(a, 0) for a in interpretations
            ),
            "82.10_false": sum(not line10(a, b) for a, b in pairs),
            "84_equivalent_on": len(pairs),
        }

    # Complementing any subset of the predicate occurrences is allowed.
    def first(bits):
        for n in range(1, 4):
            if len(bits) == 2:
                some = any(not line7(a, 0, bits) for a in unary(n))
            else:
                some = any(
                    not line10(a, b, bits) for a, b in product(unary(n), repeat=2)
                )
            if some:
                return n

    return {
        "counts": counts,
        "bar_tests": {
            size: {"".join(map(str, b)): first(b) for b in product((0, 1), repeat=size)}
            for size in (2, 5)
        },
    }


def binary_masks(n):
    data = np.arange(1 << (2 * n * n), dtype=np.uint32)
    return {
        p: (
            (
                data[:, None, None]
                >> np.arange(i * n * n, (i + 1) * n * n, dtype=np.uint32).reshape(n, n)
            )
            & 1
        ).astype(bool)
        for i, p in enumerate("AB")
    }


def clause(rel, d, pair):
    diag = np.diagonal(rel[d], axis1=-2, axis2=-1)
    result = diag[..., :, None] | ~diag[..., None, :]
    if pair:
        result |= rel[pair[0]] | ~np.swapaxes(rel[pair[1]], -2, -1)
    return result


def holds(rel, variant):
    if variant == "F":
        matrix = rel["A"] | ~np.swapaxes(rel["A"], -2, -1)
    else:
        matrix = clause(rel, "A", "AA" if variant != "diag" else "") & clause(
            rel, "B", variant if variant != "diag" else ""
        )
    return matrix.all(axis=-1).any(axis=-1)


def enumerate_models(n):
    if n not in (1, 2, 3):
        raise ValueError("full enumeration ends at three")
    rel = binary_masks(n)
    out = {v: int((~holds(rel, v)).sum()) for v in ["AA", "AB", "BA", "BB", "diag"]}
    # F uses only one binary relation. B contributes 2**(n*n) copies.
    out["F"] = int((~holds(rel, "F")).sum()) // (1 << (n * n))
    return out


def required(v, x, y, d):
    if v != "F":
        yield (d, x, x), 0
        yield (d, y, y), 1
    if v != "diag":
        p, q = "AA" if d == "A" else v
        yield (p, x, y), 0
        yield (q, y, x), 1


def counterexample(n, v):
    """For each x select a y and a failed clause. No table of all binary structures."""
    names = "A" if v == "F" else "AB"
    options = [[(y, d) for y in range(n) if x != y for d in names] for x in range(n)]
    for path in product(*options):
        needs = {}
        if not all(
            needs.setdefault(k, value) == value
            for x, (y, d) in enumerate(path)
            for k, value in required(v, x, y, d)
        ):
            continue
        rel = {
            d: np.array(
                [[bool(needs.get((d, x, y), 0)) for y in range(n)] for x in range(n)]
            )
            for d in names
        }
        if holds(rel, v):
            raise AssertionError("spurious countermodel")
        return {
            "path": path,
            "relations": {
                d: ["".join("1" if v else "0" for v in row) for row in r]
                for d, r in rel.items()
            },
        }


def equality(n):
    d = range(n)

    def statements(a):
        top = any(
            x != y and all(not (a[x] and a[y]) or a[z] for z in d) for x in d for y in d
        )
        bracket = not any(a[x] and a[y] and x != y for x in d for y in d) or all(a)
        end = all(any(not (a[x] and a[y]) or x == y for y in d) for x in d)
        return top, bracket, end

    return [
        sum(not b for b in col)
        for col in zip(*(statements(a) for a in unary(n)), strict=True)
    ]


def report():
    full = {n: enumerate_models(n) for n in (1, 2, 3)}
    cases = {}
    for v in full[1]:
        models = [counterexample(n, v) for n in (1, 2, 3, 4)]
        assert all(bool(m) == bool(full[n][v]) for n, m in enumerate(models[:3], 1))
        cases[v] = next(dict(n=n, **m) for n, m in enumerate(models, 1) if m)
    return {
        "unary": unary_tables(),
        "binary_false": full,
        "first_counterexample": cases,
        "equality_false": {n: equality(n) for n in range(1, 6)},
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
