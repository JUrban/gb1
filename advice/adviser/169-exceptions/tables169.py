"""Construct proof-valid candidate sets and, separately, the photographic trials."""

import sys
from functools import cache, reduce
from itertools import combinations
from operator import or_
from pathlib import Path
from typing import NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "168-clean"))
import clean168 as m

q = m.q
c = q.c


def rules(row):
    it = iter(map(int, row))
    return c.FIXED + tuple(
        tuple(next(it) if x is None else x for x in rule) for rule in c.LAYOUT
    )


def valid(row):
    """All 512 truth assignments. Every rule needs a private witness."""
    t = m.f.t
    forbidden = list(map(t.forbidden, rules(row)))
    return reduce(or_, forbidden) == t.TARGET and t.independent(forbidden)


def edits(row, slots):
    for i in slots:
        for v in range(1, 8):
            if v == row[i]:
                continue
            y = row.copy()
            y[i] = v
            if valid(y):
                yield i, v, y


@cache
def pool():
    """One exception anywhere. No dependence on agreed positions or their values."""
    adjacent, strict = q.linked()
    # Relabeling entire return arrows preserves independence and consequences.
    # A single replacement commutes with this relabeling up to its position.
    near = np.array([y for x in adjacent for _, _, y in edits(x, range(24))])
    changed = np.vstack([near[:, idx] for idx in q.ret.reassign()])
    flipped = []
    for j in (11, 16):
        alt = strict.copy()
        alt[:, [j, j + 1]] = alt[:, [j + 1, j]]
        flipped.append(alt)
    extra = np.unique(np.vstack([changed, *flipped]), axis=0)
    all_rows = np.vstack([strict, extra])
    if len(np.unique(all_rows, axis=0)) != len(all_rows):
        raise ValueError("overlap with paired readings")
    return all_rows, len(strict)


class Case(NamedTuple):
    name: str
    sources: np.ndarray
    key: np.ndarray
    weight: float


def cases():
    """Only here use reference values to choose perturbations and their keys."""
    key = m.f.reference()
    order = np.arange(24)
    yield Case("original", order, key, 1.0)
    strict = q.linked()[1][:, m.CLEAR]
    for i, j in combinations(m.CLEAR, 2):
        if key[i] == key[j]:
            continue
        ids = order.copy()
        ids[[i, j]] = ids[[j, i]]
        y = key[ids]
        if valid(y):
            inside = (strict == y[m.CLEAR]).all(axis=1).any()
            name = "control" if inside else "reversal"
            yield Case(f"{name} {i + 1}-{j + 1}", ids, y, 1.0)
    for i, v, y in edits(key, m.CLEAR):
        donors = m.CLEAR[key[m.CLEAR] == v]
        if not len(donors):
            raise ValueError("missing example")
        for j in donors:
            ids = order.copy()
            ids[i] = j
            yield Case(f"replace {i + 1} by {v}/8", ids, y, 1.0 / len(donors))


if __name__ == "__main__":
    rows, cut = pool()
    print("paired / extended", cut, len(rows))
    for trial in cases():
        ids = trial.sources
        print(trial.name, "from", ids[ids != np.arange(24)] + 1, "weight", trial.weight)
