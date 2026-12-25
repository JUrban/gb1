"""Reopen the dyadic search after the blind reading of 40.07. Standard library only."""

import itertools
import runpy
from fractions import Fraction
from pathlib import Path

# Use 07's transparent set implementation to check fast enumeration on survivors.
old = runpy.run_path(str(Path(__file__).resolve().parents[1] / "07-hertz/dyadic.py"))
# Grid units are eighths. Columns are in manuscript order, not numerical order.
ITEMS = [(0, 4, 8), (0, 2, 4), (4, 6, 8), (0, 1, 2), (2, 3, 4), (4, 5, 6), (6, 7, 8)]
NORMAL = tuple(r for l, m, r in ITEMS)
BIT = [1 << i for i in range(9)]
GOALS = [sum(BIT[i:]) for i in range(9)]


def rules(extras):
    out = [(BIT[0], BIT[8])]
    for (l, m, r), e in zip(ITEMS, extras, strict=True):
        out.extend([(BIT[l] | BIT[e], BIT[m]), (BIT[m], BIT[r])])
    return out


def reach(seed, laws, skip=-1):
    while True:
        prev = seed
        for j, (premise, conclusion) in enumerate(laws):
            if j != skip and premise & seed == premise:
                seed |= conclusion
        if prev == seed:
            return seed


def valid(laws):
    # Each odd eighth reaches the next even one. The point 1 needs no rule.
    # No rule can introduce anything below the least index known.
    return all(reach(BIT[i], laws) == GOALS[i] for i in (4, 2, 6, 0))


def independent(laws):
    return not any(reach(ant, laws, i) & end for i, (ant, end) in enumerate(laws))


def original_check(extras):
    laws = old["rules_for"](list(old["intervals"](3)), [Fraction(e, 8) for e in extras])
    return old["valid"]({Fraction(i, 8) for i in range(9)}, laws), old["independent"](
        laws
    )


def label(n):
    return str(Fraction(n, 8))


def report(name, choices):
    count = good = 0
    survivors = []
    for extras in itertools.product(*choices):
        count += 1
        laws = rules(extras)
        if valid(laws):
            good += 1
            if independent(laws):
                assert original_check(extras) == (True, True)
                survivors.append(extras)
    print(
        f"{name}   tried {count}   right closure {good}   independent among those {len(survivors)}"
    )
    for (_, m, _), vals in zip(ITEMS, zip(*survivors, strict=True), strict=True):
        print(f"  into {label(m)}   " + " ".join(map(label, sorted(set(vals)))))
    assert NORMAL in survivors
    return set(survivors)


def main():
    # The previously reported 40.03 stays fixed. e=l encodes a one-premise rule.
    early = [[8]] + [[l] + list(range(r, 9, r - l)) for l, m, r in ITEMS[1:]]
    expanded = [[8]] + [list(range(0, 9, m - l)) for l, m, r in ITEMS[1:]]
    before = report("Earlier grid points only, as in 07", early)
    assert len(before) == 3
    after = report("Include current level, even self and leftward choices", expanded)
    assert before <= after and len(after) == 40
    observed = {s for s in after if s[:5] == NORMAL[:5] and s[6] == 8}
    print(
        "Given other slots as read, second premise into 5/8",
        sorted(label(e[5]) for e in observed),
    )
    assert {s[5] for s in observed} == {6, 7}
    compatible = {s for s in observed if s[5] in (3, 6)}
    assert compatible == {NORMAL}
    for i in range(len(ITEMS)):
        for e in range(9):
            edit = list(NORMAL)
            edit[i] = e
            laws = rules(edit)
            assert (valid(laws), independent(laws)) == original_check(edit)
    print("Cross-checked all 63 single changes (including the original at each slot)")
    # A true set closed under the alternative rules, with 1/2 true, 5/8 false.
    for depth in range(3, 8):
        items = list(old["intervals"](depth))
        right = [r for _, _, _, r in items]
        right[5] = Fraction(3, 8)
        bad = old["rules_for"](items, right)
        witness = {Fraction(1, 2)} | {
            Fraction(i, 2**depth) for i in range(3 * 2 ** (depth - 2), 2**depth + 1)
        }
        assert old["closure"]({Fraction(1, 2)}, bad) == witness
        assert not old["failures"](witness, bad)
        right[5] = Fraction(3, 4)
        assert old["failures"](witness, old["rules_for"](items, right)) == [11]
    print("Closed counterexample for 3/8 checked at depths 3 through 7")
    print(
        "With observed numeral candidates 3/4 or 3/8, only",
        label(next(iter(compatible))[5]),
        "remains",
    )


if __name__ == "__main__":
    main()
