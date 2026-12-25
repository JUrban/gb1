"""Small truth tables for the two ordinary propositional examples on 10.

Scope supplied by the reader is explicit. No inference about the shape of
a letter or the marks Bernays actually drew follows from this calculation.
"""

import json
from itertools import product

BOOL = (False, True)
OPS = ("∨", "∧")
CLAUSES = ("A∨B", "A∨¬B", "¬A∨B", "¬A∨¬B")


def op(sign, x, y):
    if sign == "∨":
        return x or y
    if sign == "∧":
        return x and y
    raise ValueError(sign)


def clause(name, a, b):
    return dict(
        zip(CLAUSES, (a or b, a or not b, not a or b, not a or not b), strict=True)
    )[name]


def implication(a, b):
    return not a or b


def application():
    for a, b in product(BOOL, repeat=2):
        original = implication(a and b, a)
        contrary = implication(not a, not (a and b))
        expanded = implication(not a, not a or not b)
        if not (original and original == contrary == expanded):
            raise ValueError("failed contraposition")
        x, y = not a, not b
        if implication(not x, not x or not y) != implication(a, a or b):
            raise ValueError("failed ditto")
    return {"valuations": 4, "identity": True}


def expansion():
    # X = ¬A ∨ B. Candidate X OUTER (C INNER ¬C).
    rows = list(product(BOOL, repeat=3))
    equal = []
    matching_step = []
    for outer, inner in product(OPS, repeat=2):
        if all(
            op(outer, clause("¬A∨B", a, b), op(inner, c, not c)) == clause("¬A∨B", a, b)
            for a, b, c in rows
        ):
            equal.append([outer, inner])
            # Single distribution produces (X OUTER C) INNER (X OUTER ¬C).
            generated = (inner, (outer, "X", "C"), (outer, "X", "¬C"))
            next_line = ("∧", ("∨", "X", "C"), ("∨", "X", "¬C"))
            if generated == next_line:
                matching_step.append([outer, inner])
    failures = []
    for a, b, c in rows:
        x = clause("¬A∨B", a, b)
        if ((x or c) and (x or not c)) != x:
            raise ValueError("scope check")
        default = (not a) or b or (c and not a) or b or not c
        if default != x:
            failures.append(list(map(int, [a, b, c])))
    return {
        "operator_pairs": 4,
        "equivalent": equal,
        "one_distribution": matching_step,
        "and_binds_tighter_failures_ABC": failures,
    }


def complement():
    rows = list(product(BOOL, repeat=2))
    consistent = []
    step = []
    for triple in product(CLAUSES, repeat=3):
        if not all(
            all(clause(name, a, b) for name in triple) == (not implication(a, b))
            for a, b in rows
        ):
            continue
        consistent.append(triple)
        # Match the displayed A ∧ (¬A ∨ ¬B) by contracting a prefix.
        if triple[2] == "¬A∨¬B" and all(
            (clause(triple[0], a, b) and clause(triple[1], a, b)) == a for a, b in rows
        ):
            step.append(triple)
    for a, b in rows:
        first = a and clause("¬A∨¬B", a, b)
        expanded = op("∧", a, not a) or op("∧", a, not b)
        if not (first == expanded == (a and not b) == (not implication(a, b))):
            raise ValueError("end of example")
    return {
        "ordered_triples": len(CLAUSES) ** 3,
        "equivalent": len(consistent),
        "contract_first_pair": step,
        "first_B_unbarred": [t for t in step if t[0].endswith("∨B")],
    }


def report():
    return {
        "lines_06_09": application(),
        "lines_12_13": expansion(),
        "lines_16_19": complement(),
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, ensure_ascii=False))
