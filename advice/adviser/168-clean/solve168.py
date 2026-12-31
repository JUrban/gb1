"""Maximize the sum of ink scores over the page 40 proof layouts in study 158."""

import sys
from functools import cache
from itertools import permutations, product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "158-index"))
import chains158 as c
import return158 as ret

TOL = 1e-10


def places(form):
    return np.array(
        [
            j
            for j, shape in enumerate(f for f in c.LAYOUT for v in f if v is None)
            if shape == form
        ]
    )


def assignments(rules):
    """Within a single shape allow all orders and both orders of free premises."""
    for seq in permutations(rules):
        options = [(r, (r[1], r[0], r[2])) if c.shape(r) == c.V else (r,) for r in seq]
        for choice in product(*options):
            yield [v for rule in choice for v in rule if v not in (0, 8)]


def compile_group(bases, form):
    distinct = {}
    ids = []
    for base in bases:
        rules = tuple(sorted(r for r in base if c.shape(r) == form))
        ids.append(distinct.setdefault(rules, len(distinct)))
    rows = np.array([list(assignments(rs)) for rs in distinct], dtype=np.int8)
    return places(form), rows, np.array(ids)


@cache
def layout():
    left, right = c.unordered()
    return c.expand(left, True), [compile_group(right, f) for f in (c.U, c.B, c.E, c.V)]


@cache
def linked():
    adjacent = ret.paired(c.factors())
    pool = np.vstack([adjacent[:, index] for index in ret.reassign()])
    return adjacent, pool


def totals(ink, slots, rows):
    """Ink columns are 1/8 through 7/8. Put batch last for contiguous lookups."""
    return sum(
        ink[j, vs - 1] for j, vs in zip(slots, np.moveaxis(rows, -1, 0), strict=True)
    )


def tied(scores):
    return (scores >= scores.max(axis=0) - TOL).sum(axis=0) > 1


def choose(ink, slots, rows):
    scores = totals(ink, slots, rows)
    return rows[scores.argmax(axis=0)], tied(scores)


def proof(ink):
    """Input shape (24,7,batch). Take independent placement maxima per rule shape."""
    (left, small), groups = layout()
    batch = np.arange(ink.shape[-1])
    page = np.zeros((len(batch), 24), dtype=np.int8)
    page[:, left], ties = choose(ink, left, small)
    best, parts = 0, []
    for slots, rows, ids in groups:
        scores = totals(ink, slots, rows)
        best = best + scores.max(axis=1)[ids]
        parts.append((slots, rows, ids, scores))
    base = best.argmax(axis=0)
    ties |= tied(best)
    for slots, rows, ids, scores in parts:
        group = ids[base]
        finalist = scores[group, :, batch].T
        ties |= tied(finalist)
        page[:, slots] = rows[group, finalist.argmax(axis=0)]
    return page, ties


def solve(ink):
    yield "local", 1 + ink.argmax(axis=1).T, tied(ink.transpose(1, 0, 2)).any(axis=0)
    yield "proof", *proof(ink)
    adjacent, free = linked()
    yield "free", *choose(ink, np.arange(24), free)
    yield "adjacent", *choose(ink, np.arange(24), adjacent)
