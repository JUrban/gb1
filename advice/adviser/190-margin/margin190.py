"""Pick which position borrows a 2 using only the three source indices."""

import sys
from pathlib import Path
from typing import NamedTuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "189-source"))
import pool189 as pool

src = pool.src
inv = src.inv
FIXED = inv.loc.FIXED
METHODS = ("separate", "left", "right", "weak", "strong", "twos", "both")
GROUPS = ("original", "control", "missing", "duplicate", "22", "changed")


class Choice(NamedTuple):
    names: tuple
    margins: dict
    sides: dict


class Record(NamedTuple):
    trial: src.Trial
    group: str
    missing: int | None
    choice: Choice
    pairs: np.ndarray
    extra: np.ndarray


def trials(boxes, alternate):
    """Exchange the two trios on each page throughout the old study design."""
    if not alternate:
        yield from src.trials(boxes)
        return
    original, _, _ = src.p.inventory(boxes)
    others = inv.groups(boxes)
    exchange = {}
    for page, old in original.items():
        for i, j in zip(old, others[page][:3], strict=True):
            exchange[i] = j
            exchange[j] = i

    def move(key):
        return exchange.get(key, key)

    for t in src.trials(boxes):
        yield src.Trial(
            t.page,
            move(t.slot),
            move(t.donor),
            tuple(map(move, t.source)),
            tuple(map(move, t.targets)),
        )


def weaker(margins):
    left, right = margins
    if abs(left - right) <= inv.TOL:
        return None
    return int(right < left)


def choose(cuts, ids, one, twos, cut):
    """Fix names before varying the reference used for the margin."""
    names = src.lab.ranked(cuts, ids, one, twos, cut, None)[FIXED]
    if names is None:
        raise ValueError("tied assignment")
    return evaluate(cuts, ids, one, twos, cut, names)


def evaluate(cuts, ids, one, twos, cut, names):
    """Allow a different source split for naming and choosing in the diagnosis."""
    examples = []
    for side in (0, 1):
        (i,) = [i for i, name in zip(ids, names, strict=True) if name[side] == "2"]
        examples.append(cuts[i].get(cut, cuts[i][0])[side])
    sims = inv.loc.n.c.a.scores(examples, [one, *twos.values()]).mean(0)
    differences = (sims[:, 1:] - sims[:, :1]).T
    margins = dict(zip(twos, map(tuple, differences), strict=True))
    return Choice(names, margins, {key: weaker(v) for key, v in margins.items()})


def read(cuts, ids, targets, cut, decision):
    raw, twos, _, both = pool.read(cuts, ids, targets, cut, decision.names)

    def share(side):
        result = raw.copy()
        if side is not None:
            result[:, side] = twos[:, side]
        return result

    weak = decision.sides[FIXED]
    strong = None if weak is None else 1 - weak
    return np.stack([raw, share(0), share(1), share(weak), share(strong), twos, both])


def experiment(boxes, cuts, one, twos, alternate, cut):
    extra = tuple(i for i, box in enumerate(boxes) if (box.page, box.row) == (93, 5))
    choices = {
        t: choose(cuts, t.source, one, twos, cut) for t in trials(boxes, alternate)
    }
    results = []
    for t, choice in choices.items():
        targets = t.targets + extra
        calls = read(cuts, t.source, targets, cut, choice)
        truth = np.array([[int(d) - 1 for d in boxes[i].label] for i in targets])
        hits = (calls == truth).all(axis=2)
        n = len(t.targets)
        results.append(
            Record(
                t,
                pool.group(boxes, t),
                pool.missing(boxes, t),
                choice,
                hits[:, :n],
                hits[:, n:],
            )
        )
    return results


def subset(rows, group):
    if group == "changed":
        return [r for r in rows if r.group in ("missing", "duplicate", "22")]
    return [r for r in rows if r.group == group]


def by_reference(rows, key):
    """Use the already scored left/right choices without renaming the trio."""
    correct = count = hits = 0
    for r in rows:
        side = r.choice.sides[key]
        if side is not None:
            count += 1
            correct += side == r.missing
        hits += int(r.pairs[0 if side is None else side + 1].sum())
    return correct, count, hits


def report(rows, boxes, cut):
    for page in (83, 86, None):
        group = [r for r in rows if page is None or r.trial.page == page]
        for label in GROUPS:
            cases = subset(group, label)
            main = np.concatenate([r.pairs for r in cases], axis=1)
            extra = np.concatenate([r.extra for r in cases], axis=1)
            hits = main.sum(1)
            print(
                page,
                label,
                len(cases),
                main.shape[1],
                *hits,
                "coin",
                hits[1:3].mean(),
                "p93",
                *extra.sum(1),
            )
            if label in ("missing", "changed"):
                print("fix harm", *pool.totals(main)[:, 1:].tolist())
        missing = subset(group, "missing")
        for side in (0, 1):
            cases = [r for r in missing if r.missing == side]
            print(
                page,
                "missing side",
                side,
                "found tried pairs",
                *by_reference(cases, FIXED),
            )
    for key in rows[0].choice.sides:
        print(
            "reference",
            key,
            *by_reference(subset(rows, "missing"), key),
            "changed",
            by_reference(subset(rows, "changed"), key)[2],
        )
    if cut == 0:
        for r in rows:
            t = r.trial
            if r.missing is not None or t.slot is None:
                swap = (
                    "-"
                    if t.slot is None
                    else f"{boxes[t.slot].bounds[0]}->{boxes[t.donor].bounds[0]}"
                )
                print(
                    "margin",
                    t.page,
                    swap,
                    r.missing,
                    r.choice.sides[FIXED],
                    *[round(float(x), 5) for x in r.choice.margins[FIXED]],
                    *r.pairs.sum(1),
                )


if __name__ == "__main__":
    data = inv.loc.inputs()
    print("source group trios pairs", *METHODS, "coin p93", *METHODS)
    for alternate in (False, True):
        for cut in (0, "parts"):
            print("alternate", alternate, "cut", cut)
            report(experiment(*data, alternate, cut), data[0], cut)
