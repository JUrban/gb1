"""A five-value counterexample to exchange without mixed elimination (c07 L71)."""

import json
from itertools import product

# Up-sets of a root (bit 4) below two leaves (bits 1 and 2).
ZERO, L, R, U, TOP = VALUES = (0, 1, 2, 3, 7)
REGULAR = (ZERO, L, R, TOP)
NAMES = dict(zip(VALUES, ("0", "L", "R", "U", "1"), strict=True))


def imp(x, y):
    # Union of every up-set z satisfying (x ∩ z) ⊆ y.
    result = ZERO
    for z in VALUES:
        if ((x & z) | y) == y:
            result |= z
    return result


def neg(x):
    return imp(x, ZERO)


def iff(x, y):
    return imp(x, y) & imp(y, x)


def vee(x, y):
    return x | y


def circle(x, y):
    return neg(neg(x | y))


def eliminate(op, a, b, c):
    return imp(imp(a, c), imp(imp(b, c), imp(op(a, b), c)))


def base(a, b, c):
    # As read in units/c06/page022/argument.md. No group V.
    return {
        "I1": imp(a, imp(b, a)),
        "I2": imp(imp(a, imp(a, b)), imp(a, b)),
        "I3": imp(imp(a, imp(b, c)), imp(b, imp(a, c))),
        "I4": imp(imp(b, c), imp(imp(a, b), imp(a, c))),
        "II1": imp(a & b, a),
        "II2": imp(a & b, b),
        "II3": imp(imp(a, b), imp(imp(a, c), imp(a, b & c))),
        "IV1": imp(iff(a, b), imp(a, b)),
        "IV2": imp(iff(a, b), imp(b, a)),
        "IV3": imp(imp(a, b), imp(imp(b, a), iff(a, b))),
        "III1 vee": imp(a, vee(a, b)),
        "III2 vee": imp(b, vee(a, b)),
        "III1 circle": imp(a, circle(a, b)),
        "III2 circle": imp(b, circle(a, b)),
        "III3 vee": eliminate(vee, a, b, c),
    }


def check():
    # Validating a larger set of instances suffices for the restricted system.
    assert all(
        f(x, y) in REGULAR
        for x, y in product(REGULAR, repeat=2)
        for f in (int.__and__, imp, iff, circle)
    )
    assert all(neg(x) in REGULAR for x in REGULAR)
    triples = list(product(VALUES, repeat=3))
    for x, y, z in triples:
        assert all(v == TOP for v in base(x, y, z).values())
        if z in REGULAR:
            assert eliminate(circle, x, y, z) == TOP
        if x == TOP and imp(x, y) == TOP:
            assert y == TOP

    missing = [(x, y, z) for x, y, z in triples if eliminate(circle, x, y, z) != TOP]
    # Over ALL five values, adding even just the crossed instances
    # C = x vee y in circle elimination blocks this counterexample.
    failures = {}
    for label, f in {
        "18": lambda a, b: imp(vee(a, b), circle(a, b)) == TOP,
        "19": lambda a, b: imp(circle(a, b), vee(a, b)) == TOP,
        "20_detachment": lambda a, b: (
            circle(a, imp(a, b)) != TOP or vee(a, imp(a, b)) == TOP
        ),
    }.items():
        failures[label] = [
            [NAMES[a], NAMES[b]] for a, b in product(REGULAR, repeat=2) if not f(a, b)
        ]
    return {
        "valid_over_125_triples": sorted(base(0, 0, 0)),
        "circle_regular_target_instances": sum(z in REGULAR for _, _, z in triples),
        "circle_elimination_failures_unrestricted": [
            [NAMES[x] for x in t] for t in missing
        ],
        "failures_regular_atomic_assignments": failures,
        "row20_at_L_0": {
            "A": NAMES[L],
            "B": NAMES[ZERO],
            "A->B": NAMES[imp(L, ZERO)],
            "premise": NAMES[circle(L, imp(L, ZERO))],
            "conclusion": NAMES[vee(L, imp(L, ZERO))],
        },
        "literal_IV3_at_1_1_0": NAMES[
            imp(imp(TOP, TOP), imp(imp(TOP, TOP), iff(TOP, ZERO)))
        ],
        "double_negation_elimination_at_U": NAMES[imp(neg(neg(U)), U)],
    }


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
