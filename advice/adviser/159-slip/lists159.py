"""Read the premise lists on 35.19–22 and keep derivability separate."""

import re
from functools import cache
from itertools import combinations, permutations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
# Right-associated implication chains at 35.11–16, final character = head.
# A singleton is a fact. The V row explicitly includes R, S and T.
PREMISES = ("ABEFT", "BCDS", "ABR", "RSTUV", *"ABCDEFU")
INDICES = tuple(range(1, len(PREMISES) + 1))
GOALS = "TSRV"
LENGTHS = (5, 4, 3, 2)
EXTRA = ("", "", "", "RST")
INDEX = re.compile(r"\\mathfrak\{P\}_\{?(\d+)\}?")


def witness(reader):
    path = ROOT / f"annotations/gaps2930/answers/wave1/{reader}03/page035.edits.tsv"
    results = {}
    for line in path.read_text().splitlines():
        row, kind, _, tex, *_ = line.split("\t")
        n = int(row[1:])
        if (
            kind != "formula"
            or not INDEX.search(tex)
            or n not in (*range(11, 17), *range(19, 23))
        ):
            continue
        if n in results:
            raise ValueError("duplicate row")
        nums = tuple(map(int, INDEX.findall(tex)))
        symbols = "".join(re.findall("[A-Z]", INDEX.sub("", tex)))
        results[n] = (nums, symbols)
    assert tuple(i for n in range(11, 17) for i in results[n][0]) == INDICES
    assert "".join(results[n][1] for n in range(11, 17)) == "".join(PREMISES)
    assert tuple(results[n][1] for n in range(19, 23)) == EXTRA
    return tuple(results[n][0] for n in range(19, 23))


def reference():
    rows = witness("c")
    assert rows == witness("f") and tuple(map(len, rows)) == LENGTHS
    return rows


def derive(row, selection):
    facts = set(EXTRA[row])
    while True:
        updated = facts.copy()
        for k in selection:
            rule = PREMISES[k - 1]
            if facts.issuperset(rule[:-1]):
                updated.add(rule[-1])
        if updated == facts:
            return GOALS[row] in facts
        facts = updated


def models():
    """All truth assignments on the eleven letters as sets of true atoms."""
    letters = sorted(set("".join(PREMISES)))
    for bits in product((False, True), repeat=len(letters)):
        yield {x for x, b in zip(letters, bits, strict=True) if b}


def falsifiers(row):
    """Evaluate material implications from the inside out, independently."""
    for true in models():
        if GOALS[row] in true or not true.issuperset(EXTRA[row]):
            continue
        accepted = set()
        for k, rule in enumerate(PREMISES, 1):
            value = rule[-1] in true
            for a in reversed(rule[:-1]):
                value = (a not in true) or value
            if value:
                accepted.add(k)
        yield true, accepted


@cache
def lists(row):
    return tuple(combinations(INDICES, LENGTHS[row]))


@cache
def support(row):
    good = [xs for xs in lists(row) if derive(row, xs)]
    if len(good) != 1:
        raise ValueError(f"unexpected number of supports for {GOALS[row]}")
    return good[0]


@cache
def menu(row, mode):
    if mode == "increasing":
        return lists(row)
    required = support(row)
    if mode == "proof":
        return tuple(permutations(required))
    if mode == "ordered proof":
        return (required,)
    if mode == "position":
        return tuple(
            xs
            for xs in lists(row)
            if sum(a != b for a, b in zip(xs, required, strict=True)) <= 1
        )
    if mode == "set":
        return tuple(xs for xs in lists(row) if len(set(required) - set(xs)) <= 1)
    raise ValueError(mode)


def verify():
    for row, size in enumerate(LENGTHS):
        failed = list(falsifiers(row))
        definite = [
            xs for xs in lists(row) if not any(m.issuperset(xs) for _, m in failed)
        ]
        assert definite == [support(row)]
        assert all(not derive(row, x) for x in combinations(support(row), size - 1))
        print(
            row + 19,
            GOALS[row],
            "examined",
            len(lists(row)),
            "support",
            support(row),
            "position/set including original",
            len(menu(row, "position")),
            len(menu(row, "set")),
        )
    for row, xs in enumerate(reference()):
        print(row + 19, xs, "follows", derive(row, xs))
        if not derive(row, xs):
            changes = [
                xs[:i] + (k,) + xs[i + 1 :]
                for i in range(len(xs))
                for k in INDICES
                if k not in xs
            ]
            print(
                "single written substitutions that work",
                [x for x in changes if derive(row, x)],
            )
            examples = (
                true for true, allowed in falsifiers(row) if allowed.issuperset(xs)
            )
            print("counterexample, true letters only", sorted(min(examples, key=len)))


if __name__ == "__main__":
    verify()
