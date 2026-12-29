"""Exploratory check of one observed internal comma difference on p055."""

import itertools
import json
import re
from collections import Counter

from rows130 import fc, gaps, replay

CALL = re.compile(r"Zw\s*\(([a-d,\s]+)\)")


def calls(tokens):
    return [
        "".join(m.split())
        for t in tokens
        if not t["struck"]
        for m in CALL.findall(t["text"])
    ]


def data():
    rows = {}
    for _, _, r, a, b in replay((g for g in gaps() if g[1] == 55), Counter()):
        x, y = calls(a), calls(b)
        if [s.replace(",", "") for s in x] != [s.replace(",", "") for s in y]:
            raise ValueError("check letter order")
        rows[r] = (x, y)
        if r == 5:
            fc.compare(a, b, "p055")
            (reading,) = [tok["second"] for tok in a if "second" in tok]
            if not reading["same"] or not reading.get("divided", {}).get("joined"):
                raise ValueError("recheck H108 join")
    return rows


def letterseq(rows, r):
    return tuple(s.replace(",", "") for s in rows[r][0])


def meaning(seq, models):
    """Truth of a disjunction in each interpretation of the distinct triples."""
    return tuple(any(s in true for s in seq) for true in models)


def predict(six, reduced, tail):
    """No access to the disputed terms. Assume three distinct variables."""
    expanded = reduced + tuple(s[::-1] for s in reduced)
    if Counter(expanded) != Counter(six):
        raise ValueError("reversal does not recover all permutations")
    models = [
        {s for s, v in zip(six, bits, strict=True) if v}
        for bits in itertools.product((0, 1), repeat=6)
    ]
    sym = [m for m in models if {t[::-1] for t in m} == m]
    target = meaning(reduced, sym)
    pairs = list(itertools.product(six, repeat=2))
    equivalent = [p for p in pairs if meaning(p + tail, sym) == target]
    complete = [p for p in pairs if Counter(p + tail) == Counter(expanded)]
    return pairs, equivalent, complete, models, sym


def result():
    rows = data()
    detail = {}
    for k, label in enumerate(("collator", "second")):
        all_calls = [s for pair in rows.values() for s in pair[k]]
        detail[label] = Counter(1 + s.count(",") for s in all_calls)
    choices = letterseq(rows, 4)
    if choices != ("abc", "cba"):
        raise ValueError("check reversal rule")
    six = tuple("".join(t) for t in itertools.permutations(choices[0]))
    reduced = letterseq(rows, 18) + letterseq(rows, 19)
    tail = letterseq(rows, 6)
    visible = rows[5][1][1][0]
    all_pairs, equivalent, complete, models, sym = predict(six, reduced, tail)

    # Score against the row only after enumerating the alternatives.
    actual = letterseq(rows, 5) + tail
    if Counter(actual) != Counter(six):
        raise ValueError("check six-term hypothesis")

    def starts(options):
        return [p for p in options if p[1][0] == visible]

    corrupt = [
        actual[:i] + (s,) + actual[i + 1 :]
        for i, t in enumerate(actual)
        for s in six
        if s != t
    ]
    return {
        "calls_by_arity": detail,
        "second_call_r05": [p[1] for p in rows[5]],
        "A_models": len(sym),
        "B_prime": reduced,
        "B": actual,
        "pairs": {
            "all": len(all_pairs),
            "equivalent_under_A": len(equivalent),
            "six_once": len(complete),
            "equivalent_with_initial": len(starts(equivalent)),
            "six_once_with_initial": starts(complete),
        },
        "substitutions": {
            "tested": len(corrupt),
            "equivalent_under_A": sum(
                meaning(t, sym) == meaning(actual, sym) for t in corrupt
            ),
            "equivalent_without_A": sum(
                meaning(t, models) == meaning(actual, models) for t in corrupt
            ),
            "six_once": sum(Counter(t) == Counter(six) for t in corrupt),
        },
    }


if __name__ == "__main__":
    print(json.dumps(result(), indent=2, sort_keys=True))
