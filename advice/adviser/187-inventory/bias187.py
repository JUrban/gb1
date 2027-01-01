"""Does a constant preference for 2 explain the false repetition warnings?"""

import numpy as np

import inventory187 as inv

TWOS = np.array([s.count("2") for s in inv.LABELS])


def offset(values):
    """22 minus 11 adds the two half margins. Use all halves, by view."""
    return (values[:, :, 3] - values[:, :, 0]).mean(axis=1) / 2


def adjust(values, shift):
    return values - shift[:, None, None] * TWOS


def intervals(values):
    """For each view solve all best_complete >= repeat inequalities in the offset."""
    complete = inv.fit(values, inv.COMPLETE)[3]
    gains = values[:, np.arange(4), inv.REPEAT].sum(axis=-1) - complete[:, None]
    extra = TWOS[inv.REPEAT].sum(axis=1) - 4
    results = []
    for row in gains:

        def best(mask, scores):
            position = np.flatnonzero(mask)[np.argmax(scores)]
            return float(scores.max()), inv.code(inv.REPEAT[position])

        lo = best(extra > 0, row[extra > 0] / extra[extra > 0])
        hi = best(extra < 0, -row[extra < 0] / extra[extra < 0])
        neutral = best(extra == 0, row[extra == 0])
        results.append((lo, (-hi[0], hi[1]), neutral))
    return results


def inputs(boxes, cuts, one, twos):
    ids = [i for group in inv.groups(boxes).values() for i in group]
    cal = [i for i, b in enumerate(boxes) if (b.page, b.row) == (93, 5)]
    if [boxes[i].label for i in cal] != ["12", "12"]:
        raise ValueError("check balance of calibration indices")
    bank = inv.scores(ids + cal, cuts, one, twos, 0)
    return bank, offset(np.stack([bank[i] for i in cal], axis=1))


def readers(external):
    return {
        "unchanged": inv.read,
        "page93": lambda x: inv.read(adjust(x, external)),
        "within": lambda x: inv.read(adjust(x, offset(x))),
    }


def report(boxes, cuts, one, twos):
    bank, external = inputs(boxes, cuts, one, twos)
    print("offset 93", external.round(6))
    for page, ids in inv.groups(boxes).items():
        values = np.stack([bank[i] for i in ids], axis=1)
        print(page, "offset within", offset(values).round(6))
        for view, limits in enumerate(intervals(values)):
            scores = values[view, np.arange(4), inv.COMPLETE].sum(axis=1)
            print(page, view, "best complete", inv.code(inv.COMPLETE[scores.argmax()]))
            for kind, (value, assignment) in zip(
                ("lower", "upper", "balanced gain"), limits, strict=True
            ):
                print(kind, round(value, 6), assignment)
    for name, reader in readers(external).items():
        print(name)
        rows = inv.trials(inv.cases(boxes), bank, reader)
        for page in inv.groups(boxes):
            inv.summarize(rows, page)
            for balanced in (True, False):
                group = [
                    c
                    for c in rows
                    if c.page == page
                    and len(set(c.truth)) == 3
                    and (sum(TWOS[i] for i in c.truth) == 4) == balanced
                ]
                print(
                    page,
                    "balanced" if balanced else "unbalanced",
                    len(group),
                    "flags",
                    sum(rows[c].flag for c in group),
                    "repeat exact",
                    sum(rows[c].repeat == c.truth for c in group),
                )


if __name__ == "__main__":
    report(*inv.loc.inputs())
