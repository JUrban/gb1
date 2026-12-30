"""Cross-check by forward chaining from the separate C and F texts."""

import re
from collections import Counter
from itertools import product

import table157 as t


def parse(reader):
    path = t.ROOT / f"annotations/gaps2930/answers/wave1/{reader}04/page040.edits.tsv"
    rules = []
    key = []
    for line in path.read_text().splitlines():
        address, kind, _, tex, *_ = line.split("\t")
        row = int(address[1:])
        if row not in (2, 3, 4, 6, 7) or kind != "formula":
            continue
        for formula in tex.strip("$").replace(r"\ ", " ").split(","):
            left, right = formula.split(r"\to")
            if len(right.split()) != 1:
                raise ValueError(formula)
            symbols = []
            for s in left.split() + right.split():
                if s in ("a_0", "a_1"):
                    symbols.append(int(s[-1]) * 8)
                else:
                    hit = re.fullmatch(r"a_\{\\frac\{(\d)\}\{(\d)\}\}", s)
                    if hit is None:
                        raise ValueError(s)
                    n, d = map(int, hit.groups())
                    if row <= 3:
                        symbols.append(8 * n // d)
                    else:
                        key.append(d)
                        symbols.append(-n)
            rules.append(tuple(symbols))
    return tuple(rules), tuple(key)


def variants(rule):
    # Negative fields stand for fractions with the given numerator.
    for ds in product(*[(2, 4, 8) for x in rule if x < 0]):
        it = iter(ds)
        values = [x if x >= 0 else -x * 8 // next(it) for x in rule]
        if any(x > 8 for x in values):
            continue
        prem = frozenset(values[:-1])
        head = values[-1]
        if head >= min(prem):
            yield ds, (prem, head)


def reach(start, rules, omit=None):
    known = set(start)
    while True:
        n = len(known)
        for j, (body, head) in enumerate(rules):
            if j != omit and body <= known:
                known.add(head)
        if len(known) == n:
            return known


def forward(skeleton):
    menus = [list(variants(r)) for r in skeleton]
    chosen = []
    digits = []
    # From each singleton below 1 we must be able to make a first move.
    # Each point above 0 must be the head of at least one useful rule.
    moves = set(range(8))
    heads = set(range(1, 9))
    required = []
    for menu in reversed(menus):
        required.append((moves, heads))
        for _, (body, goal) in menu:
            if goal in body:
                continue
            heads = heads - {goal}
            if len(body) == 1:
                moves = moves - body
    required.reverse()

    def visit(i, starts, ends):
        if i == len(menus):
            # Downward implications are already excluded by the minimum check.
            if all(x + 1 in reach([x], chosen) for x in range(8)):
                independent = all(
                    h not in reach(b, chosen, j) for j, (b, h) in enumerate(chosen)
                )
                yield sum(digits, ()), independent
            return
        need_m, need_h = required[i]
        for ds, (body, goal) in menus[i]:
            m, h = starts, ends
            if goal not in body:
                h = h | {goal}
                if len(body) == 1:
                    m = m | body
            if not (need_m <= m and need_h <= h):
                continue
            chosen.append((body, goal))
            digits.append(ds)
            yield from visit(i + 1, m, h)
            digits.pop()
            chosen.pop()

    yield from visit(0, set(), set())


def audit():
    base, key = parse("c")
    if (base, key) != parse("f"):
        raise ValueError("reader disagreement")
    print(
        "C and F excluding bracketed places",
        Counter(d for i, d in enumerate(key) if i not in t.UNCERTAIN),
    )
    confirmed = list(forward(base))
    n, answers = t.search()
    if n != len(confirmed) or answers != sorted(ds for ds, ok in confirmed if ok):
        raise ValueError("solver disagreement")
    print("checked by forward chaining", n, len(answers))
    t.show("closure only", [ds for ds, ok in confirmed])
    return confirmed


if __name__ == "__main__":
    audit()
