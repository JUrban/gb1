"""Recover readings of the dyadic table using valuations on the eighths grid."""

import re
from collections import Counter
from functools import cache
from itertools import product
from math import prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIGITS = (2, 4, 8)
ROWS = (4, 6, 7)


def table():
    """Keep numerators in the rule skeleton. Singletons are fixed eighths-grid indices."""
    rules = []
    key = []
    lines = []
    for line in (ROOT / "annotations/formulas/p040.tsv").read_text().splitlines()[1:]:
        address, _, tex, *_ = line.split("\t")
        row = int(address)
        for formula in tex.split("$")[1::2]:
            lhs, rhs = formula.replace(r"\,", " ").split(r"\seq")
            if len(rhs.split()) != 1:
                raise ValueError(formula)
            fields = []
            for token in lhs.split() + rhs.split():
                if token in ("a_0", "a_1"):
                    fields.append((int(token[-1]) * 8,))
                elif row == 3 and token == "a_{1/2}":
                    fields.append((4,))
                else:
                    m = re.fullmatch(r"a_\{(\d)/(\d|\[\d\])\}", token)
                    if row not in ROWS or m is None:
                        raise ValueError(token)
                    num = int(m[1])
                    fields.append((num, len(key)))
                    key.append(m[2])
                    lines.append(row)
            rules.append(tuple(fields))
    return tuple(rules), tuple(key), tuple(lines)


RULES, KEY, LINES = table()
AGREED = {i: int(d) for i, d in enumerate(KEY) if d.isdigit()}
UNCERTAIN = tuple(i for i in range(len(KEY)) if i not in AGREED)
NUMS = tuple(n for rule in RULES for n, *slot in rule if slot)
OPTIONS = tuple(tuple(d for d in DIGITS if n < d) for n in NUMS)


def instantiate(rule, ds):
    """Numerical indices in eighths, last field the consequent."""
    return tuple(n if not slot else n * 8 // ds[slot[0]] for n, *slot in rule)


@cache
def forbidden(rule):
    """Bit t indicates truth assignment t violates this rule."""
    left = sum(1 << x for x in set(rule[:-1]))
    right = 1 << rule[-1]
    return sum(1 << t for t in range(512) if t & left == left and not t & right)


TARGET = 0
QUARTERS = 0
for x in range(8):
    TARGET |= forbidden((x, x + 1))
    if x % 2 == 0:
        QUARTERS |= forbidden((x, x + 2))


def alternatives(rule, options):
    slots = [i for _, *rest in rule for i in rest]
    for choice in product(*(options[i] for i in slots)):
        ds = dict(zip(slots, choice, strict=True))
        cover = forbidden(instantiate(rule, ds))
        if not cover & ~TARGET:
            yield choice, cover


def independent(masks):
    # A rule has a private witness iff some valuation violates this rule alone.
    union = twice = 0
    for m in masks:
        twice |= union & m
        union |= m
    return all(m & ~twice for m in masks)


def search(options=OPTIONS, rules=RULES):
    """Exact count of equivalent tables and list of independent ones."""
    menus = [list(alternatives(r, options)) for r in rules]
    order = sorted(range(len(menus)), key=lambda i: len(menus[i]))
    future = [0] * (len(order) + 1)
    for j in reversed(range(len(order))):
        future[j] = future[j + 1]
        for _, cover in menus[order[j]]:
            future[j] |= cover
    masks = [0] * len(order)
    selected = [()] * len(order)
    survivors = []

    def visit(j, missing):
        if missing & ~future[j]:
            return 0
        if j == len(order):
            if independent(masks):
                survivors.append(sum(selected, ()))
            return 1
        i = order[j]
        n = 0
        for digits, cover in menus[i]:
            selected[i] = digits
            masks[i] = cover
            n += visit(j + 1, missing & ~cover)
        return n

    n = visit(0, TARGET)
    return n, sorted(survivors)


def early(ds):
    mask = 0
    for rule in RULES[:7]:
        row = instantiate(rule, ds)
        if any(x % 2 for x in row):
            return False
        mask |= forbidden(row)
    return mask == QUARTERS


def compatible(ds, hidden):
    return all(d == ds[i] for i, d in AGREED.items() if LINES[i] != hidden)


def show(name, results):
    domains = [set(col) for col in zip(*results, strict=True)]
    print(name, len(results), "forced", sum(len(col) == 1 for col in domains))
    for line in ROWS:
        print(
            line,
            " ".join(
                "".join(map(str, sorted(col)))
                for i, col in enumerate(domains)
                if LINES[i] == line
            ),
        )
    print("pair", Counter(tuple(ds[i] for i in UNCERTAIN) for ds in results))
    print(
        "agree outside hidden row",
        {row: sum(compatible(ds, row) for ds in results) for row in (None, *ROWS)},
    )


if __name__ == "__main__":
    print("agreed digits", Counter(AGREED.values()), "uncertain", UNCERTAIN)
    print("all", prod(map(len, OPTIONS)))
    n, results = search()
    print("exact closure", n)
    show("independent", results)
    show("including earlier step", [ds for ds in results if early(ds)])
