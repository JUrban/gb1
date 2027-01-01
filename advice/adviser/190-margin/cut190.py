"""Change one source at a time, then separate the roles of its two halves."""

from itertools import combinations

import numpy as np

import margin190 as m


def change(cuts, ids, sides=(0, 1)):
    result = list(cuts)
    for i in ids:
        pair = cuts[i]
        if "parts" in pair:
            result[i] = {
                0: tuple(pair["parts" if k in sides else 0][k] for k in (0, 1))
            }
    return result


def diagnose(boxes, cuts, one, twos, cases, updated, stages="NMR"):
    """Use the changed splits in naming, margin calculation and/or target reading."""
    naming = updated if "N" in stages else cuts
    margins = updated if "M" in stages else cuts
    reading = updated if "R" in stages else cuts
    outcomes = []
    for t in cases:
        names = m.src.lab.ranked(naming, t.source, one, twos, 0, None)[m.FIXED]
        if names is None:
            raise ValueError("tied assignment")
        choice = m.evaluate(margins, t.source, one, twos, 0, names)
        calls = m.read(reading, t.source, t.targets, 0, choice)[m.METHODS.index("weak")]
        truth = np.array([[int(d) - 1 for d in boxes[i].label] for i in t.targets])
        outcomes.append((choice, (calls == truth).all(axis=1)))
    return outcomes


def report(boxes, cuts, one, twos):
    cases = [t for t in m.trials(boxes, True) if t.page == 86]
    sources = sorted({i for t in cases for i in t.source})
    targets = sorted({i for t in cases for i in t.targets})
    six = [i for i, t in enumerate(cases) if m.pool.missing(boxes, t) == 0]
    original = next(i for i, t in enumerate(cases) if t.slot is None)
    changed = [
        i
        for i, t in enumerate(cases)
        if m.pool.group(boxes, t) not in ("original", "control")
    ]

    def x(i):
        return boxes[i].bounds[0]

    baseline = diagnose(boxes, cuts, one, twos, cases, cuts)

    def show(tag, updated, stages="NMR", detail=False):
        result = diagnose(boxes, cuts, one, twos, cases, updated, stages)
        found = sum(result[i][0].sides[m.FIXED] == 0 for i in six)
        renamed = sum(
            a[0].names != b[0].names for a, b in zip(baseline, result, strict=True)
        )
        totals = [
            sum(int(result[i][1].sum()) for i in ids)
            for ids in (six, changed, [original])
        ]
        print(tag, stages, renamed, found, *totals)
        if detail:
            for i in [original, *six]:
                t = cases[i]
                d, hits = result[i]
                print(
                    " ",
                    tag,
                    "donor",
                    x(t.donor) if t.donor is not None else "-",
                    sorted(zip(map(x, t.source), d.names, strict=True)),
                    *[round(float(y), 5) for y in d.margins[m.FIXED]],
                    "missed",
                    *[x(j) for j, h in zip(t.targets, hits, strict=True) if not h],
                )

    print("split stages renamed/31 found/6 pairs/30 changed/110 intact/5")
    show("base", cuts, detail=True)
    show("sources", change(cuts, sources), detail=True)
    show("targets", change(cuts, targets))
    show("all", change(cuts, sources + targets))
    shared = [i for i in sources if all(i in cases[j].source for j in six)]
    show("common", change(cuts, shared), detail=True)
    for i in sources:
        if "parts" not in cuts[i]:
            print(x(i), "no parts")
            continue
        common = i in shared
        show(x(i), change(cuts, [i]), detail=common)
        if common:
            for k in (0, 1):
                print(
                    "pixels",
                    x(i),
                    k,
                    *[np.count_nonzero(cuts[i][cut][k]) for cut in (0, "parts")],
                )
                updated = change(cuts, [i], (k,))
                for n in (1, 2, 3):
                    for subset in combinations("NMR", n):
                        show(f"{x(i)}.{k}", updated, "".join(subset))


if __name__ == "__main__":
    report(*m.inv.loc.inputs())
