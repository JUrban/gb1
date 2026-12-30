"""Open one more reading anywhere, keeping the same denominator search."""

from collections import Counter

import table157 as t


def perturb(slot, replacement):
    rules = tuple(
        tuple((replacement, slot) if field[1:] == (slot,) else field for field in rule)
        for rule in t.RULES
    )
    options = list(t.OPTIONS)
    options[slot] = tuple(d for d in t.DIGITS if d > replacement)
    return t.search(options, rules)


def replay():
    for slot, n in enumerate(t.NUMS):
        for r in (1, 3, 5, 7):
            if r == n:
                continue
            count, tables = perturb(slot, r)
            pairs = Counter(tuple(ds[j] for j in t.UNCERTAIN) for ds in tables)
            yield slot, r, count, pairs


if __name__ == "__main__":
    runs = list(replay())
    for i, r, n, pairs in runs:
        if pairs:
            print(i + 1, t.NUMS[i], "to", r, "closure", n, "independent", pairs)
    print(
        "tested",
        len(runs),
        "closure",
        sum(n > 0 for _, _, n, _ in runs),
        "independent",
        sum(bool(p) for *_, p in runs),
    )
