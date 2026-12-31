"""Recover every tied premise pair using only the other agreed positions."""

import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "171-numerators"))
import offset171 as o

h, m, q = o.h, o.m, o.h.q
HIDDEN = np.array([*h.PAIR, *m.f.t.UNCERTAIN])
VISIBLE = np.setdiff1d(np.arange(24), HIDDEN)
PAIR = list(h.PAIR)


def pools():
    yield "strict", q.linked()[1]
    yield "order", h.candidates(True)[0]
    yield "exception", h.candidates(False)[0]


def completions():
    """Supply only the agreed context. Vary the four unknowns independently."""
    context = h.KEY[VISIBLE]
    for name, rows in pools():
        yield name, rows[(rows[:, VISIBLE] == context).all(axis=1)]
    row = np.empty(24, dtype=int)
    row[VISIBLE] = context
    valid = []
    for choice in product(range(1, 8), repeat=len(HIDDEN)):
        row[HIDDEN] = choice
        if h.t.valid(row):
            valid.append(row.copy())
    yield "proof", np.array(valid)


def pair_set(pairs):
    return frozenset(tuple(map(int, p)) for p in pairs)


def support(scores, pairs):
    """Preserve the union over all maximizers in each gallery."""
    best = scores.max(axis=0)
    return [pair_set(pairs[tied]) for tied in (scores >= best - q.TOL).T]


def proof(ink):
    # The zero-premise factor is independent of this pair. In the other
    # factor, optimize all shapes except the one carrying both premises.
    _, groups = q.layout()
    base = 0
    for slots, rows, ids in groups[:-1]:
        base = base + q.totals(ink, slots, rows).max(axis=1)[ids]
    slots, rows, ids = groups[-1]
    if list(slots[:2]) != PAIR:
        raise ValueError("check location of first free premise pair")
    score = base[:, None, :] + q.totals(ink, slots, rows)[ids]
    return support(score.reshape(-1, ink.shape[-1]), rows[ids, :, :2].reshape(-1, 2))


def infer(visible):
    ink = np.zeros((24, *visible.shape[1:]))
    ink[VISIBLE] = visible
    for name, rows in pools():
        yield name, support(q.totals(ink, VISIBLE, rows[:, VISIBLE]), rows[:, PAIR])
    yield "proof", proof(ink)


def scores(page, bank, shift):
    boxes = m.boxes()
    masks = [
        m.s.views(page, boxes[j + offset], shift)[0][1]
        for offset in (0, 24)
        for j in VISIBLE
    ]
    return m.a.scores([masks], bank, False)[0].transpose(0, 2, 1).copy()


def run(pages):
    bank = m.a.galleries(pages[39], False)
    counts = defaultdict(Counter)
    for shift in m.s.SHIFTS:
        for name, answers in infer(scores(pages[40], bank, shift)):
            counts[name].update(answers)
    return counts


def numerators(pairs):
    return pair_set(m.f.NUMS[list(pair)] for pair in pairs)


def safe(pairs):
    return bool(pairs) and all(max(p) <= 3 for p in numerators(pairs))


def report(counts):
    for name, rows in completions():
        pairs = pair_set(rows[:, PAIR])
        print(name, len(rows), "completions. Pairs in eighths", sorted(pairs))
        print("numerators", sorted(numerators(pairs)))
        for slots in ((), (0,), (1,), (0, 1)):
            rest = {p for p in pairs if all(m.f.DENS[p[j]] != 8 for j in slots)}
            print("exclude 8 at", slots, "remaining", len(rest), "safe", safe(rest))
        stats = Counter()
        for choices, n in counts[name].items():
            stats["settings"] += n
            stats["recorded"] += n * ((2, 4) in choices)
            stats["reversed"] += n * ((4, 2) in choices)
            stats["contains 5 or 7"] += n * (not safe(choices))
            stats["all exact-context options"] += n * (choices >= pairs)
            stats["same set"] += n * (choices == pairs)
            stats["exactly one pair"] += n * (len(choices) == 1)
        print("photographic context", dict(stats), "distinct sets", len(counts[name]))
        for choices, n in counts[name].most_common(5):
            print(n, sorted(choices))


if __name__ == "__main__":
    cv2.setNumThreads(1)
    report(run(m.f.d.l.masks()))
