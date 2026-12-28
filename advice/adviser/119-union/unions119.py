"""Finite illustrations of scope in the union example. No input from the edition."""

import json
from collections import Counter
from fractions import Fraction
from functools import reduce
from operator import or_


def join(sets):
    return reduce(or_, sets, 0)


def audit(n):
    """n ordered points. Nonempty proper initial segments, omitting the density condition."""
    if not 1 <= n <= 4:
        raise ValueError("bounded example only")
    full = 2**n - 1
    subsets = range(full + 1)
    cuts = {2**k - 1 for k in range(1, n)}
    counts = Counter(
        total=0,
        agree=0,
        changed=0,
        changed_both_cuts=0,
        only_cuts=0,
        some_cut=0,
        some_cut_changed=0,
        some_cut_agree_despite_noncut=0,
        restricted_changed=0,
        predicate_implies_cut_changed=0,
    )
    for mask in range(2 ** len(subsets)):
        family = {r for r in subsets if mask >> r & 1}
        good = family & cuts
        plain, guarded = join(family), join(good)
        restricted = join(r for r in cuts if r in family)
        counts["total"] += 1
        counts["restricted_changed"] += int(restricted != guarded)
        counts["agree" if plain == guarded else "changed"] += 1
        if plain != guarded and plain in cuts and guarded in cuts:
            counts["changed_both_cuts"] += 1
        if family <= cuts:
            counts["only_cuts"] += 1
            counts["predicate_implies_cut_changed"] += int(plain != guarded)
        if good:
            counts["some_cut"] += 1
            counts["some_cut_changed"] += int(plain != guarded)
            counts["some_cut_agree_despite_noncut"] += int(
                plain == guarded and family != good
            )
        # Necessity and sufficiency. Does a bad witness add an uncovered point?
        if (plain != guarded) != any(r & ~guarded for r in family - cuts):
            raise ValueError("inconsistent membership test")
    return counts


def rational(q):
    """Check the illustrative identities on the given positive rational argument."""
    if not isinstance(q, Fraction) or q <= 0:
        raise ValueError("expected a positive rational")
    cut = q < 1
    hidden = Fraction(1, 2) <= q < 1
    exposed = 1 <= q < 2
    if (cut or hidden) != cut or (cut or exposed) != (q < 2):
        raise ValueError("unexpected interval union")
    return cut, cut or hidden, cut or exposed


def report():
    return {
        "finite": {n: audit(n) for n in range(1, 5)},
        "rational_spot_checks_guarded_hidden_exposed": {
            str(q): rational(q)
            for q in map(Fraction, ["1/4", "1/2", "3/4", "1", "3/2", "2", "3"])
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
