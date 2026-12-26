"""What does an unknown binary stroke mean, and where is the root?"""

import json
from itertools import permutations, product

# Hand segmented at the German comparative or ditto marks. No stroke lengths.
# Truth values are in the order AB = 00, 01, 10, 11.
LEAVES = ("AA", "ABAB", "AABB", "ABB")
GOALS = ("1100", "0001", "0111", "1101")  # not A, and, or, A implies B
TABLES = tuple(map("".join, product("01", repeat=4)))


def trees(letters):
    if len(letters) == 1:
        yield letters
    for split in range(1, len(letters)):
        yield from product(trees(letters[:split]), trees(letters[split:]))


def pretty(t):
    return t if isinstance(t, str) else f"({pretty(t[0])}/{pretty(t[1])})"


def root(t):
    return sum(c in "AB" for c in pretty(t[0]))


def output(t, op):
    if isinstance(t, str):
        return {"A": "0011", "B": "0101"}[t]
    a, b = (output(x, op) for x in t)
    return "".join(op[2 * int(x) + int(y)] for x, y in zip(a, b, strict=True))


def solve(leaves=LEAVES, goals=GOALS, allowed=None):
    if len(goals) != len(leaves):
        raise ValueError("missing equation")
    for op in TABLES:
        groups = []
        for i, (word, wanted) in enumerate(zip(leaves, goals, strict=True)):
            groups.append(
                [
                    t
                    for t in trees(word)
                    if (wanted is None or output(t, op) == wanted)
                    and (allowed is None or root(t) in allowed[i])
                ]
            )
        for grouping in product(*groups):
            yield op, grouping


def mask(i, stroke):
    """Further probes after seeing the ink. Learn the connective on the other rows."""
    word = LEAVES[i]
    other = LEAVES[:i] + LEAVES[i + 1 :]
    goals = GOALS[:i] + GOALS[i + 1 :]
    ops = {op for op, _ in solve(other, goals)}

    def values(candidate):
        return {(root(t), output(t, op)) for t in trees(candidate) for op in ops}

    def completions(j):
        return [
            c
            for c in "AB"
            if any(v == GOALS[i] for _, v in values(word[:j] + c + word[j + 1 :]))
        ]

    return {
        "missing_one_letter": [completions(j) for j in range(len(word))],
        "missing_all_letters": [
            "".join(letters)
            for letters in product("AB", repeat=len(word))
            if (stroke, GOALS[i]) in values("".join(letters))
        ],
        "without_target_with_observed_root": sorted(
            {v for s, v in values(word) if s == stroke}
        ),
    }


def run():
    joint = list(solve())
    ops = {op for op, _ in joint}
    by_row = []
    for i, (word, target) in enumerate(zip(LEAVES, GOALS, strict=True)):
        without = GOALS[:i] + (None,) + GOALS[i + 1 :]
        alternatives = list(solve(goals=without))
        alone = list(solve((word,), (target,)))
        by_row.append(
            {
                "row": 10 + i,
                "operands": word,
                "target": target,
                "alone": len(alone),
                "operators_alone": sorted({op for op, _ in alone}),
                "joint_roots": sorted({root(ts[i]) for _, ts in joint}),
                "without_target_operators": sorted({op for op, _ in alternatives}),
                "without_target_values": sorted(
                    {output(ts[i], op) for op, ts in alternatives}
                ),
                "parses": [
                    [op, pretty(t), root(t), output(t, op)]
                    for op in sorted(ops)
                    for t in trees(word)
                ],
            }
        )
    # The observations come in only now.
    reported = (1, 2, 2, 1)
    for i, stroke in enumerate(reported):
        by_row[i].update(mask(i, stroke))
    root_sets = [{r} for r in reported]
    opposite = [
        set(range(1, len(w))) - {r} if len(w) > 2 else {1}
        for w, r in zip(LEAVES, reported, strict=True)
    ]

    def valid(goals):
        return next(solve(goals=goals), None) is not None

    return {
        "rows": by_row,
        "all_assignments": sum(1 for _ in solve(goals=(None,) * 4)),
        "solutions": [[op, *map(pretty, ts)] for op, ts in joint],
        "root_patterns": sorted({tuple(map(root, ts)) for _, ts in joint}),
        "reported_long_as_root": len(list(solve(allowed=root_sets))),
        "reported_long_never_root": len(list(solve(allowed=opposite))),
        "target_permutations_admitting_exact_solution": [
            p for p in permutations(GOALS) if valid(p)
        ],
        "left_associative": len(list(solve(allowed=[{len(w) - 1} for w in LEAVES]))),
        "right_associative": len(list(solve(allowed=[{1}] * 4))),
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
