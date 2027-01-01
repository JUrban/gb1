"""Can the structure ab bc ac supply examples of an unseen digit?"""

import sys
from itertools import permutations, product
from pathlib import Path
from typing import NamedTuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "186-locate"))
import locate186 as loc

DIGITS = "123"
PERMS = tuple(map("".join, permutations(DIGITS)))
ALL = tuple(map("".join, product(DIGITS, repeat=3)))
ROLES = np.array([0, 1, 1, 2, 0, 2])
TOL = 1e-10
METHODS = ("direct", "pool", "position", "add3", "given")
CUTS = (0, "parts")


class Outcome(NamedTuple):
    pairs: int
    threes: int
    false: int
    controls: int
    extra: int


def inputs():
    boxes, cuts, one, twos = loc.inputs()
    # The third definition on page 35 is for the direct and naming controls only.
    s = loc.n.c.t.s
    three = s.views(s.x.r.mask(), s.x.r.boxes()[2], (0, 0))[0][1]
    return boxes, cuts, one, twos, three


def group(boxes, row):
    return tuple(i for i, b in enumerate(boxes) if (b.page, b.row) == (86, row))


def targets(boxes, row):
    test = group(boxes, 9 - row) + group(boxes, 24)
    return test + tuple(
        i
        for i, b in enumerate(boxes)
        if b.page in (83, 86, 93) and not (b.page == 86 and b.row in (4, 5, 24))
    )


def halves(cuts, ids, split):
    return [x for i in ids for x in cuts[i].get(split, cuts[i][0])]


def examples(cuts, ids, split, omit_first):
    masks = halves(cuts, ids, split)
    index = np.arange(6)[int(omit_first) :]
    return [masks[i] for i in index], ROLES[index], index % 2


def cosine(masks, refs):
    return loc.n.c.a.scores(masks, refs).mean(0)


def assign(scores, roles, candidates=PERMS):
    """Column d is similarity to the named example d+1. Missing 3 has zero weight."""
    means = [scores[roles == r].mean(0) for r in range(3)]
    totals = np.array(
        [
            sum(
                means[r][int(d) - 1]
                for r, d in enumerate(name)
                if int(d) <= scores.shape[1]
            )
            for name in candidates
        ]
    )
    order = np.argsort(-totals)
    gap = totals[order[0]] - totals[order[1]]
    return (candidates[order[0]] if gap > TOL else None), float(gap)


def transfer(sim, roles, sides, name, method, external=None):
    """Each target half is independent. No knowledge of the target clause."""
    labels = np.array(list(name))[roles]
    values = np.empty((len(sim), 3))
    for k, d in enumerate(DIGITS):
        use = labels == d
        if method == "add3" and d != "3":
            values[:, k] = external[:, k]
        else:
            values[:, k] = sim[:, use].mean(1)
            if method == "position":
                for side in (0, 1):
                    same = use & (sides == side)
                    if same.any():
                        values[side::2, k] = sim[side::2, same].mean(1)
    return values


def predict(values):
    top = values.max(1, keepdims=True)
    calls = np.where((values >= top - TOL).sum(1) == 1, values.argmax(1) + 1, 0)
    return calls.reshape(-1, 2)


def correct(boxes, ids, calls):
    truth = np.array([[int(d) for d in boxes[i].label] for i in ids])
    valid = np.array(
        [(boxes[i].page, boxes[i].row, boxes[i].bounds[0]) != (86, 5, 374) for i in ids]
    )
    pairs = (calls == truth).all(1) & valid
    return Outcome(
        int(pairs.sum()),
        int(((truth == 3) & (calls == 3)).sum()),
        int((calls[4:] == 3).sum()),
        int(pairs[4:].sum()),
        int(pairs[3]),
    )


def setup(data, row, source_cut):
    boxes, cuts, one, twos, three = data
    masks, roles, sides = examples(cuts, group(boxes, row), source_cut, row == 5)
    values = cosine(masks, [one, *twos.values(), three])
    names = {key: assign(values[:, [0, i]], roles) for i, key in enumerate(twos, 1)}
    full = values[:, [0, 1 + list(twos).index(loc.FIXED), -1]]
    return masks, roles, sides, names, assign(full, roles), assign(full, roles, ALL)


def run(data, row, source_cut, target_cut):
    boxes, cuts, one, twos, three = data
    masks, roles, sides, names, _, _ = setup(data, row, source_cut)
    name = names[loc.FIXED][0]
    ids = targets(boxes, row)
    query = halves(cuts, ids, target_cut)
    direct = cosine(query, [one, twos[loc.FIXED], three])
    sim = cosine(query, masks)

    def read(label, method="pool"):
        if label is None:
            return np.zeros_like(direct)
        return transfer(sim, roles, sides, label, method, direct[:, :2])

    scores = {
        "direct": direct,
        "pool": read(name),
        "position": read(name, "position"),
        "add3": read(name, "add3"),
        "given": read({4: "123", 5: "132"}[row]),
    }
    results = {key: correct(boxes, ids, predict(v)) for key, v in scores.items()}
    random = np.mean([correct(boxes, ids, predict(read(n))) for n in PERMS], axis=0)
    varied = {k: correct(boxes, ids, predict(read(n))) for k, (n, _) in names.items()}
    return ids, scores, results, random, varied


def report(data):
    boxes = data[0]
    print("source names, gap: two examples / three / allow repeats / vary only 2")
    for row, sc in product((4, 5, 9), CUTS):
        _, _, _, names, full, free = setup(data, row, sc)
        print(
            row,
            sc,
            *[f"{x} {gap:.5f}" for x, gap in [names[loc.FIXED], full, free]],
            *[f"{k}={v[0]}" for k, v in names.items()],
        )
    print(
        "row source-cut target-cut method pairs threes false-on-controls control-pairs extra-23"
    )
    for row, sc, tc in product((4, 5), CUTS, CUTS):
        ids, scores, results, random, varied = run(data, row, sc, tc)
        for key, result in results.items():
            print(row, sc, tc, key, *result)
        print(row, sc, tc, "random", *np.round(random, 3))
        if sc == tc == 0:
            for key, v in scores.items():
                calls = predict(v)
                print("pred", row, key, *["".join(map(str, p)) for p in calls])
                if row == 4:
                    print("overwrite", key, *np.round(v[0], 5))
            for key, counts in varied.items():
                print("vary", row, key, *counts)
            print(
                "targets",
                *[f"{boxes[i].page}.{boxes[i].row}/{boxes[i].bounds[0]}" for i in ids],
            )


if __name__ == "__main__":
    report(inputs())
