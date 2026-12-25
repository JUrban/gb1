"""Small executable tests of the mathematical readings. No manuscript images used."""

from collections import Counter
from itertools import product


def infinity(n):
    # Condition used only with a source and at least one successor for every node.
    counts = Counter()
    for mask in range(1 << (n * n)):
        pred = [{x for x in range(n) if mask & (1 << (x * n + y))} for y in range(n)]
        if all(pred) or len(set.union(*pred)) < n:
            continue
        counts["base"] += 1
        # The printed working text asks for transitivity.
        if all(pred[y] <= p for p in pred for y in p):
            counts["working"] += 1
        # 120.14–15 and 124.17. Equal predecessor sets for all pairs with a common successor.
        if all(len({frozenset(pred[x]) for x in p}) <= 1 for p in pred):
            counts["alignment"] += 1
    assert counts["alignment"] == 0
    print(
        f"n={n} total with source {counts['base']}, also transitive {counts['working']}, instead with 4-variable condition {counts['alignment']}"
    )


def values(alphabet):
    def meet(x, y):
        return y if x == "w" else x if (y == "w" or x == y) else "f"

    def join(x, y):
        return y if x == "f" else x if (y == "f" or x == y) else "w"

    def imp(x, y):
        return "w" if x == y or x == "f" else y

    def tests(x, y, z):
        yield "II3", imp(imp(x, y), imp(imp(x, z), imp(x, meet(y, z))))
        yield "III3", imp(imp(y, x), imp(imp(z, x), imp(join(y, z), x)))
        yield "D1", imp(meet(x, join(y, z)), join(meet(x, y), meet(x, z)))
        yield "D2", imp(meet(join(x, y), join(x, z)), join(x, meet(y, z)))

    failures = {name: [] for name, _ in tests("w", "w", "w")}
    for triple in product(alphabet, repeat=3):
        for name, val in tests(*triple):
            if val != "w":
                failures[name].append(("".join(triple), val))
    print(
        alphabet,
        "failures by formula, first counterexample",
        {k: (len(v), v[:1]) for k, v in failures.items()},
    )
    assert ("wab", "f") in failures["II3"]
    assert not failures["III3"]
    assert dict(tests("f", "a", "b"))["III3"] == "w"
    for law in ["D1", "D2"]:
        assert bool(failures[law]) == ("c" in alphabet)


def backward():
    # Match the grouped premise replacements of p44 against the axioms from p43.
    sources = {
        "u": "abc",
        "v": "cd",
        "w": "df",
        "f": "gh",
        "k": "gi",
        "s": "guvr",
        "r": "kuvw",
    }
    p = set(sources)
    for targets, want in [
        ("s", "guvwrfk"),
        ("r", "guvwfk"),
        ("uvwk", "abcdfgi"),
        ("f", "abcdghi"),
    ]:
        assert set(targets) <= p
        p = p.difference(targets).union(*(sources[t] for t in targets))
        assert p == set(want)
        print(f"44 replace {targets}, get {''.join(sorted(p))} -> s")
    assert p == set("abcdghi")


def shift():
    # 121.13–16, test candidate meanings on the standard natural numbers.
    for name, f in [
        ("addition", lambda x, n: x + n),
        ("multiplication", lambda x, n: x * n),
        ("identity", lambda x, n: n),
        ("constant", lambda x, n: x),
    ]:
        failures = [
            (x, n)
            for x, n in product(range(5), repeat=2)
            if f(x, 0) != x or f(x, n + 1) != f(x, n) + 1
        ]
        print(
            "121",
            name,
            "first counterexample",
            failures[:1] or "none on the tested inputs",
        )
        assert bool(failures) == (name != "addition")


if __name__ == "__main__":
    for n in range(1, 5):
        infinity(n)
    for alphabet in ("wfabc", "wfab"):
        values(alphabet)
    backward()
    shift()
