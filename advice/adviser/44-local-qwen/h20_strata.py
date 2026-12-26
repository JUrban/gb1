"""Common A/B decisions conditional on gallery preference and the chain's printed side."""
from collections import Counter, defaultdict
from fractions import Fraction

from h19_agreement import law
from h19_packet import require

SIDES = ("primary", "secondary", "undecided")


def conditional(rows):
    groups = defaultdict(list)
    for r in rows:
        require(r["chain"] in ("A", "B") and all(r[k] in SIDES for k in ("sol", "opus", "cue")),
                "Unexpected vote or printed side")
        if "undecided" not in (r["opus"], r["sol"]):
            groups[r["chain"], r["cue"]].append((r["opus"], r["sol"]))
    counts = Counter({0: 1})
    n = matched = variable = 0
    mean = Fraction()
    for votes in groups.values():
        size = len(votes)
        a = sum(x == "primary" for x, _ in votes)
        b = sum(y == "primary" for _, y in votes)
        local = law(size, a, b)
        mixed = Counter()
        for i, x in counts.items():
            for j, y in local.items():
                mixed[i+j] += x*y
        counts = mixed
        n += size
        matched += sum(x == y for x, y in votes)
        variable += size if len(local) > 1 else 0
        mean += Fraction(a*b + (size-a)*(size-b), size)
    total = counts.total()
    require(matched in counts and sum(k*v for k, v in counts.items()) == mean*total,
            "Inconsistent conditional distribution")
    tail = Fraction(sum(v for k, v in counts.items() if k >= matched), total)
    return dict(common=n, matches=matched, strata=len(groups), variable=variable,
                expected=round(float(mean/n), 6) if n else None,
                excess=round(float((matched-mean)/n), 6) if n else None,
                exact_upper=str(tail) if variable else None, assignments=total,
                upper=round(float(tail), 8) if variable else None)
