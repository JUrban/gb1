"""Read four shuffled index boxes, then test whether the complete set is credible."""

import sys
from itertools import permutations, product
from pathlib import Path
from typing import NamedTuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "186-locate"))
import locate186 as loc

LABELS = ("11", "12", "21", "22")
ALL = np.array(list(product(range(4), repeat=4)))
COMPLETE = np.array(list(permutations(range(4))))
REPEAT = np.array([r for r in ALL if len(set(r)) == 3])
CUTS = (0, -2, 2, "parts")
TOL = 1e-10


class Case(NamedTuple):
    page: int
    slot: int | None
    donor: int | None
    ids: tuple
    truth: tuple


class Reading(NamedTuple):
    independent: tuple
    complete: tuple
    repeat: tuple
    gain: float
    lead: float
    flag: bool


def groups(boxes):
    page83 = [i for i, b in enumerate(boxes) if (b.page, b.row) == (83, 9)][:4]
    page86 = [i for i, b in enumerate(boxes) if b.page == 86 and b.row in (10, 11)]
    result = {83: page83, 86: page86}
    for ids in result.values():
        if sorted(boxes[i].label for i in ids) != list(LABELS):
            raise ValueError("check the four indices on each page")
    return result


def cases(boxes):
    original = groups(boxes)
    for page, base in original.items():
        (other,) = (ids for p, ids in original.items() if p != page)
        swaps = [(None, None), *product(range(4), other)]
        for slot, donor in swaps:
            ids = base.copy()
            if slot is not None:
                ids[slot] = donor
            truth = tuple(LABELS.index(boxes[i].label) for i in ids)
            yield Case(page, slot, donor, tuple(ids), truth)


def scores(ids, cuts, one, twos, cut):
    masks = [m for i in ids for m in cuts[i].get(cut, cuts[i][0])]
    digits = loc.n.c.a.scores(masks, [one, twos[loc.FIXED]]).reshape(2, len(ids), 2, 2)
    # Both views × four possible indices for each individual box.
    pairs = digits[:, :, 0, :, None] + digits[:, :, 1, None, :]
    return {
        i: row
        for i, row in zip(
            ids, pairs.reshape(2, len(ids), 4).transpose(1, 0, 2), strict=True
        )
    }


def fit(values, candidates):
    """Score each assignment in each view, then average before ranking."""
    totals = values[:, np.arange(4), candidates].sum(axis=-1)
    means = totals.mean(axis=0)
    tied = candidates[means >= means.max() - TOL]
    guess = tuple(int(col[0]) if np.all(col == col[0]) else -1 for col in tied.T)
    runner, best = np.sort(means)[-2:]
    return guess, best, best - runner, totals.max(axis=1)


def read(values):
    """The only input is a 2 views × 4 anonymous boxes × 4 candidates array."""
    independent = fit(values, ALL)[0]
    complete, score, lead, views = fit(values, COMPLETE)
    repeat, alt, _, other = fit(values, REPEAT)
    return Reading(
        independent,
        complete,
        repeat,
        alt - score,
        lead,
        bool(np.all(other > views + TOL)),
    )


def trials(examples, bank, reader=read):
    rng = np.random.default_rng(187)
    result = {}
    for case in examples:
        order = rng.permutation(4)
        values = np.stack([bank[case.ids[i]] for i in order], axis=1)
        r = reader(values)
        restored = [tuple(guess[i] for i in np.argsort(order)) for guess in r[:3]]
        result[case] = Reading(*restored, *r[3:])
    return result


def win(delta):
    return 1 if delta > TOL else 0 if delta < -TOL else 0.5


def code(guess):
    return "/".join(LABELS[i] if i >= 0 else "?" for i in guess)


def detail(rows, boxes):
    print("page slot donor truth independent complete repeat gain lead flag")
    for c, r in rows.items():
        donor = "-" if c.donor is None else boxes[c.donor].label
        print(
            c.page,
            c.slot,
            donor,
            code(c.truth),
            *(code(g) for g in r[:3]),
            f"{r.gain:.5f} {r.lead:.5f}",
            int(r.flag),
        )


def summarize(rows, page):
    (original,) = [c for c in rows if c.page == page and c.slot is None]
    controls = {
        c.slot: c
        for c in rows
        if c.page == page and c.slot is not None and len(set(c.truth)) == 4
    }
    changes = [c for c in rows if c.page == page and len(set(c.truth)) == 3]
    for name, group in (
        ("original", [original]),
        ("match", controls.values()),
        ("change", changes),
    ):
        counts = []
        for method in range(3):
            hits = [
                sum(a == b for a, b in zip(c.truth, rows[c][method], strict=True))
                for c in group
            ]
            counts.append((sum(hits), hits.count(4)))
        print(page, name, len(group), counts, "flag", sum(rows[c].flag for c in group))
    paired = []
    errors = lost = fixed = 0
    # Partition the cost of imposing completeness on a changed set.
    # Columns are correct independently, correct jointly, fixes and harms.
    trade = np.zeros((2, 4), dtype=int)
    for c in changes:
        match = rows[controls[c.slot]]
        r = rows[c]
        paired.append([win(r.gain - match.gain), win(match.lead - r.lead)])
        for i, true in enumerate(c.truth):
            a = r.independent[i] == true
            b = r.complete[i] == true
            trade[int(i == c.slot)] += [a, b, b and not a, a and not b]
            if i != c.slot:
                before = rows[original].complete[i] == true
                after = r.complete[i] == true
                errors += int(not after)
                lost += int(before and not after)
                fixed += int(after and not before)
    print(
        page,
        "paired gain / small lead",
        np.sum(paired, axis=0).tolist(),
        "ties",
        np.sum(np.array(paired) == 0.5, axis=0).tolist(),
    )
    print(page, "untouched errors / lost / fixed against original", errors, lost, fixed)
    print(
        page,
        "independent / complete / fixes / harms on untouched and donor",
        trade.tolist(),
    )


def report(boxes, cuts, one, twos):
    print(
        "Each pair counts correct boxes and exact sets, independent / complete / one repeat"
    )
    ids = [i for group in groups(boxes).values() for i in group]
    for cut in CUTS:
        print("cut", cut)
        rows = trials(cases(boxes), scores(ids, cuts, one, twos, cut))
        for page in groups(boxes):
            summarize(rows, page)
        if cut == 0:
            detail(rows, boxes)


if __name__ == "__main__":
    report(*loc.inputs())
