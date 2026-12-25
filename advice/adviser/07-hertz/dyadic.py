"""Reconstruct the two basis arguments on pp. 38–40. Python 3.10+, standard library."""

from fractions import Fraction
from itertools import product
from math import prod


def closure(start, rules):
    reached = set(start)
    changed = True
    while changed:
        changed = False
        for premises, goal in rules:
            if goal not in reached and premises <= reached:
                reached.add(goal)
                changed = True
    return reached


def failures(truth, rules):
    return [i for i, (p, c) in enumerate(rules) if p <= truth and c not in truth]


def prefix(n):
    up = [(set(range(k)), k) for k in range(1, n + 1)]
    down = [({k}, k - 1) for k in range(2, n + 1)]
    rules = up + down
    for i, (p, c) in enumerate(rules):
        assert failures(p, rules) == [i]
    assert closure({0}, rules) == set(range(n + 1))
    print("39, true indices 0..4, arrows indexed by conclusion")
    print(f"prefix rule k=1..4 true consequent, k=5 false, k=6..{n} false antecedent")
    print(
        "indices of broken prefix rules",
        [i + 1 for i in failures(set(range(5)), rules)],
    )
    assert failures(set(range(5)), rules) == [4]


def intervals(n):
    for d in range(n):
        for i in range(2**d):
            l, r = Fraction(i, 2**d), Fraction(i + 1, 2**d)
            yield (d, l, (l + r) / 2, r)


def rules_for(items, extras):
    out = [({0}, 1)]
    for (_, l, m, r), e in zip(items, extras, strict=True):
        out.extend([({l} if e is None else {l, e}, m), ({m}, r)])
    return out


def valid(points, rules):
    return all(closure({x}, rules) == {y for y in points if y >= x} for x in points)


def independent(rules):
    return all(
        c not in closure(p, rules[:i] + rules[i + 1 :])
        for i, (p, c) in enumerate(rules)
    )


def check(n):
    items = list(intervals(n))
    nodes = {Fraction(i, 2**n) for i in range(2**n + 1)}
    rules = rules_for(items, [r for d, l, m, r in items])
    assert valid(nodes, rules) and independent(rules)
    assert failures({0}, rules) == [0]
    for i, (_, l, m, r) in enumerate(items):
        assert failures({l} | {x for x in nodes if x >= r}, rules) == [2 * i + 1]
        assert failures({m}, rules) == [2 * i + 2]
    print(
        f"depth {n}, {len(nodes)} points, {len(rules)} explicit independence witnesses. Closure checked."
    )
    if n == 3:
        for i, (d, l, m, r) in enumerate(items):
            print(f"  ({l}, {r}) -> {m}    {m} -> {r}")
        rival = rules.copy()
        rival[3] = ({0, 1}, Fraction(1, 4))
        assert valid(nodes, rival) and not independent(rival)
        assert Fraction(1, 2) in closure({0, 1}, rival[:1] + rival[2:])
        print("Single change at 40.04 keeps closure but makes the 1/2 gate redundant.")
        # Conjectured form from the notes. Every m already has m -> r.
        # Test all l -> m and (l,e) -> m, e any older point to the right of l.
        choices = [
            [None]
            + [Fraction(j, 2**d) for j in range(1, 2**d + 1) if Fraction(j, 2**d) > l]
            for d, l, m, r in items
        ]
        count = 0
        survivors = []
        for extras in product(*choices):
            candidate = rules_for(items, extras)
            if valid(nodes, candidate):
                count += 1
                if independent(candidate):
                    survivors.append(extras)
        print(
            prod(map(len, choices)),
            "proposals,",
            count,
            "give the right closure,",
            len(survivors),
            "also independent",
        )
        assert count == 1440 and len(survivors) == 3
        assert all(e[0] == 1 for e in survivors)
        assert [i for i in range(len(items)) if len({s[i] for s in survivors}) > 1] == [
            4
        ]
        assert {s[4] for s in survivors} == {
            Fraction(1, 2),
            Fraction(3, 4),
            Fraction(1),
        }
        print(
            "Conditioning on 40.03 leaves",
            prod(map(len, choices[1:])),
            "candidates, same three survivors",
        )
        # Show these alternatives really extend beyond the displayed grid.
        more = list(intervals(4))
        for seq in survivors:
            enlarged = rules_for(
                more, list(seq) + [r for _, _, _, r in more[len(seq) :]]
            )
            assert valid(
                {Fraction(i, 16) for i in range(17)}, enlarged
            ) and independent(enlarged)
        print("Allowed extra premises by position among survivors")
        for (d, l, m, r), vals in zip(items, zip(*survivors), strict=True):
            print(f"  {m}:", sorted(set(map(str, vals))))
    return rules


if __name__ == "__main__":
    prefix(12)
    for n in range(1, 6):
        check(n)
