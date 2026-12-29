"""What do the preceding lecture and the cuts constrain without any image scores?"""

import re
from collections import Counter
from itertools import chain, combinations, permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ROWS = (2, 6, 9, 10, 11, 13, 16)
STEPS = (5, 8, 14, 17)
BLOCKS = ((0,), (1,), (2, 3, 4, 5), (6,))
ORDERS = tuple(permutations(range(7)))


def previous():
    text = (ROOT / "edition/pages/p043.md").read_text()
    lines = {}
    for row, tex in re.findall(r"^\| l(1[5-9]|21) \| `([^`]+)` \|", text, re.MULTILINE):
        s = tex.replace(r"\,", "").replace(r"\seq", ">").replace(" ", "")
        pairs = re.findall(r"([a-z]+)>([a-z])", s)
        if "".join(a + ">" + b for a, b in pairs) != s:
            raise ValueError(tex)
        lines[int(row)] = pairs
    rules = [lines[i][0] for i in (15, 16, 17, 18)] + [
        lines[i][1] for i in (15, 16, 17)
    ]
    (goal,), (start,) = lines[19], lines[21]
    if "".join(b for a, b in rules) != start[0] or start[1] != goal[1]:
        raise ValueError("unexpected page 43 structure")
    return tuple(rules), start, goal


def reference(reader="c"):
    """Scoring only. The two archived page readings differ about underlines."""
    if reader not in ("c", "f"):
        raise ValueError(reader)
    source = ROOT / f"annotations/gaps2930/answers/wave1/{reader}04/page044.edits.tsv"
    rows = {}
    for line in source.read_text().splitlines():
        fields = line.split("\t")
        m = re.fullmatch(r"r(\d+)", fields[0])
        if not m or int(m[1]) not in (3, *ROWS, *STEPS) or fields[1] != "formula":
            continue
        key = int(m[1])
        tex = fields[3].strip("$").replace(" ", "")
        if tex.startswith(r"\underline{") and tex.endswith("}"):
            tex = tex[11:-1]
        pair = re.fullmatch(r"([a-z]+)\\to([a-z])", tex)
        if pair is None or key in rows:
            raise ValueError(key)
        rows[key] = pair.groups()
    if set(rows) != {3, *ROWS, *STEPS}:
        raise ValueError("missing reference")
    return rows


def cut(current, premises):
    heads = {b for _, b in premises}
    if len(heads) != len(premises) or not heads <= current:
        return None
    return (current - heads).union(*(set(a) for a, _ in premises))


def derive(order, rules, start, serial=False):
    current = frozenset(start[0])
    out = []
    for block in BLOCKS:
        batch = [rules[order[j]] for j in block]
        if serial:
            for axiom in batch:
                current = cut(current, [axiom])
                if current is None:
                    return None
        else:
            current = cut(current, batch)
            if current is None:
                return None
        out.append(current)
    return tuple(out)


def legal(rules, start, goal, serial=False):
    candidates = {}
    for order in ORDERS:
        steps = derive(order, rules, start, serial)
        if steps is not None and steps[-1] == set(goal[0]):
            candidates[order] = steps
    return candidates


def possible(rows, target):
    """Other visible rows only. Recover one two-letter premise in a block."""
    rows = {k: v for k, v in rows.items() if k != target}
    j = ROWS.index(target)
    i = next(i for i, block in enumerate(BLOCKS) if j in block)
    current = frozenset(rows[(3, *STEPS)[i]][0])
    after = frozenset(rows[STEPS[i]][0])
    others = [rows[ROWS[k]] for k in BLOCKS[i] if j != k]
    alphabet = sorted(set(chain.from_iterable(a + b for a, b in rows.values())))
    return [
        (a + b, c)
        for a, b in combinations(alphabet, 2)
        for c in alphabet
        if c not in (a, b) and cut(current, others + [(a + b, c)]) == after
    ]


def reveal(candidates, truth, priority=None):
    """Count every question in a fixed order, including redundant ones."""
    pool = list(candidates)
    if truth not in pool:
        raise ValueError("no reference completion")
    history = []
    while len(pool) > 1:
        if priority is None:

            def cost(j, remaining=pool):
                return sum(n * n for n in Counter(k[j] for k in remaining).values())

            j = min(range(7), key=cost)
        else:
            j = priority[len(history)]
        pool = [k for k in pool if k[j] == truth[j]]
        history.append((ROWS[j], len(pool)))
    return history
