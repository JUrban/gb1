"""Change one source of supervision and measure errors carried to a different page."""

import sys
from pathlib import Path
from typing import NamedTuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "188-parallels"))
import labels188 as lab

p = lab.p
inv = lab.inv
RULES = ("views", "denominators", "ones")
GROUPS = ("original", "control", "duplicate", "22")


class Trial(NamedTuple):
    page: int
    slot: int | None
    donor: int | None
    source: tuple
    targets: tuple


class Decision(NamedTuple):
    names: tuple | None
    views: tuple
    denominators: tuple
    ones: tuple

    def flags(self):
        if self.names is None:
            return (True, True, True)
        return (
            any(r != self.names for r in self.views),
            any(r != self.names for r in self.denominators),
            min(self.ones) <= inv.TOL,
        )


class Result(NamedTuple):
    trial: Trial
    group: str
    decision: Decision
    correct: np.ndarray
    fallback: np.ndarray


def trials(boxes):
    examples, original, more = p.inventory(boxes)
    rng = np.random.default_rng(189)
    for page, ids in examples.items():
        targets = tuple(
            i
            for i in original + more
            if boxes[i].page in (83, 86) and boxes[i].page != page
        )
        donors = [i for i in original + more if boxes[i].page == page]
        yield Trial(page, None, None, tuple(map(int, rng.permutation(ids))), targets)
        for slot in ids:
            for donor in donors:
                new = [donor if i == slot else i for i in ids]
                yield Trial(
                    page, slot, donor, tuple(map(int, rng.permutation(new))), targets
                )


def kind(boxes, t):
    if t.donor is None:
        return "original"
    label = boxes[t.donor].label
    if label == boxes[t.slot].label:
        return "control"
    return "22" if label == "22" else "duplicate"


def one_margins(cuts, ids, names):
    """Per side, compare the 1/1 similarity with the stronger of the two 1/2 pairs."""
    if names is None:
        return (-np.inf, -np.inf)
    result = []
    for k, matrix in enumerate(p.similarities(cuts, 0, ids, ids)):
        a, b = [j for j, n in enumerate(names) if n[k] == "1"]
        c = 3 - a - b
        result.append(float(matrix[a, b] - max(matrix[a, c], matrix[b, c])))
    return tuple(result)


def assess(cuts, ids, one, twos):
    """Take only shuffled source crops and the external reference digits."""
    fixed = inv.loc.FIXED
    runs = lab.ranked(cuts, ids, one, twos, 0, None)
    names = runs[fixed]
    views = []
    for cut in inv.CUTS:
        bank = inv.scores(ids, cuts, one, twos, cut)
        for v in range(2):
            views.append(lab.assign(np.stack([bank[i][v, :3] for i in ids])))
    return Decision(
        names, tuple(views), tuple(runs.values()), one_margins(cuts, ids, names)
    )


def run(boxes, cuts, one, twos):
    # Freeze all decisions before comparing a source with any target.
    decisions = [(t, assess(cuts, t.source, one, twos)) for t in trials(boxes)]
    records = []
    for t, d in decisions:
        truth = np.array([boxes[i].label for i in t.targets])
        base = inv.scores(t.targets, cuts, one, twos, 0)
        votes = p.nearest(np.stack([base[i].mean(axis=0) for i in t.targets]))
        direct = np.array([inv.LABELS[j] if j >= 0 else "?" for j in votes])
        if d.names is None:
            guess = direct
        else:
            values = p.similarities(cuts, 0, t.source, t.targets)
            guess = np.array(p.name(values, d.names))
        records.append(Result(t, kind(boxes, t), d, guess == truth, direct == truth))
    return records


def matched(rows):
    """Drop in accuracy relative to controls for the same missing source."""
    loss = []
    for r in rows:
        if r.group in ("duplicate", "22"):
            controls = [
                s.correct.mean()
                for s in rows
                if s.group == "control" and s.trial.slot == r.trial.slot
            ]
            loss.append((r.group, np.mean(controls) - r.correct.mean()))
    return loss


def summary(rows):
    hits = sum(int(r.correct.sum()) for r in rows)
    total = sum(len(r.correct) for r in rows)
    base = sum(int(r.fallback.sum()) for r in rows)
    print("trials, pairs, hits, direct", len(rows), total, hits, base)
    for k, rule in enumerate(RULES):
        flags = [r for r in rows if r.decision.flags()[k]]
        fixes = sum(int((~r.correct & r.fallback).sum()) for r in flags)
        harms = sum(int((r.correct & ~r.fallback).sum()) for r in flags)
        print(rule, len(flags), fixes, harms, hits + fixes - harms)


def report(boxes, rows):
    print(
        "source, missing, donor row/x/name, group, actual, assigned, flags, correct, direct"
    )
    for r in rows:
        t = r.trial
        donor = boxes[t.donor] if t.donor is not None else None
        print(
            t.page,
            boxes[t.slot].label if donor else "-",
            f"{donor.row:02}/{donor.bounds[0]}/{donor.label}" if donor else "-",
            r.group,
            ".".join(boxes[i].label for i in t.source),
            ".".join(r.decision.names or ("?",)),
            "".join(str(int(f)) for f in r.decision.flags()),
            int(r.correct.sum()),
            int(r.fallback.sum()),
        )
    print("flags, fixes, harms, resulting hits per rule")
    for page in (83, 86, None):
        group = [r for r in rows if page is None or r.trial.page == page]
        for category in (*GROUPS, "changed"):
            subset = [
                r
                for r in group
                if r.group == category
                or (category == "changed" and r.group in ("duplicate", "22"))
            ]
            print(page, category, end=" ")
            summary(subset)
        for kind in ("duplicate", "22", "changed"):
            drops = [
                d for name, d in matched(group) if name == kind or kind == "changed"
            ]
            print(page, kind, "drop pp", round(100 * np.mean(drops), 4))


if __name__ == "__main__":
    data = inv.loc.inputs()
    report(data[0], run(*data))
