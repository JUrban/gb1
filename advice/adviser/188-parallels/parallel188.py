"""Match anonymous parallel terms and test reading with three named examples."""

import sys
from itertools import permutations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "187-inventory"))
import inventory187 as inv

MATCHES = np.array(list(permutations(range(4), 3)))
RULES = ("nearest", "mutual", "distinct")


def inventory(boxes):
    groups = inv.groups(boxes)
    targets = [i for ids in groups.values() for i in ids]
    queries = {
        p: [
            i
            for i, b in enumerate(boxes)
            if (b.page, b.row) == (p, 9) and i not in targets
        ]
        for p in groups
    }
    for ids in queries.values():
        if sorted(boxes[i].label for i in ids) != ["11", "12", "21"]:
            raise ValueError("check three parallel indices")
    rest = [
        i
        for i, b in enumerate(boxes)
        if b.label in inv.LABELS and i not in targets + queries[83] + queries[86]
    ]
    return queries, targets, rest


def similarities(cuts, cut, queries, targets, *, target_cut=None):
    """Side × query × target. Compare left with left and right with right."""

    def masks(ids, side, split):
        return [cuts[i].get(split, cuts[i][0])[side] for i in ids]

    if target_cut is None:
        target_cut = cut

    return np.stack(
        [
            inv.loc.n.c.a.scores(
                masks(queries, k, cut), masks(targets, k, target_cut)
            ).mean(axis=0)
            for k in (0, 1)
        ]
    )


def nearest(values):
    maxima = values.max(axis=1, keepdims=True)
    unique = (values >= maxima - inv.TOL).sum(axis=1) == 1
    return np.where(unique, values.argmax(axis=1), -1)


def links(values):
    """Three anonymous rows, four anonymous columns. -1 means no decision."""
    direct = nearest(values)
    reverse = nearest(values.T)
    mutual = np.array(
        [j if j >= 0 and reverse[j] == i else -1 for i, j in enumerate(direct)]
    )
    scores = values[np.arange(3), MATCHES].sum(axis=1)
    best = MATCHES[scores >= scores.max() - inv.TOL]
    distinct = np.where((best == best[0]).all(axis=0), best[0], -1)
    return np.stack([direct, mutual, distinct])


def shuffled(values, rng):
    q = rng.permutation(3)
    t = rng.permutation(4)
    guess = links(values[q][:, t])[:, np.argsort(q)]
    return np.where(guess < 0, -1, t[guess])


def counts(queries, targets, slot, guesses):
    """Hits, errors, skips when present, then false links when absent.
    Also count hits on unchanged ink and unchanged available matches.
    """
    present = np.isin(queries, targets)
    untouched = np.isin(
        queries, np.delete(targets, slot) if slot is not None else targets
    )
    taken = guesses >= 0
    hit = taken & (targets[guesses] == queries)
    return np.stack(
        [
            hit,
            present & taken & ~hit,
            present & ~taken,
            ~present & taken,
            hit & (guesses != slot),
            np.broadcast_to(untouched, hit.shape),
        ],
        axis=2,
    ).sum(axis=1)


def link_trials(boxes, cuts, cut, local):
    rng = np.random.default_rng(188)
    queries, targets, _ = inventory(boxes)
    result = {}
    for page in queries:
        source = page if local else (86 if page == 83 else 83)
        ids = queries[source]
        labels = np.array([boxes[i].label for i in ids])
        bank = similarities(cuts, cut, ids, targets).mean(axis=0)
        for c in inv.cases(boxes):
            if c.page != page:
                continue
            values = bank[:, [targets.index(i) for i in c.ids]]
            guesses = shuffled(values, rng)
            truth = np.array([boxes[i].label for i in c.ids])
            result[c] = (
                labels,
                truth,
                values,
                guesses,
                counts(labels, truth, c.slot, guesses),
            )
    return result


def margins(values, labels):
    """Mean similarity to a 2 minus that to a 1 in the same position."""
    differences = []
    for side, similarity in enumerate(values):
        one = np.array([label[side] == "1" for label in labels])
        differences.append(similarity[~one].mean(0) - similarity[one].mean(0))
    return np.array(differences).T


def name(values, labels):
    """Now use the three query names, still without any target inventory."""
    digits = inv.loc.side(margins(values, labels))
    return ["".join("12?"[x] for x in pair) for pair in digits]


def readings(boxes, cuts, one, twos, cut):
    queries, targets, rest = inventory(boxes)
    ids = targets + rest
    baseline = inv.scores(ids, cuts, one, twos, cut)
    base = nearest(np.stack([baseline[i].mean(axis=0) for i in ids]))
    results = {"old": [inv.LABELS[i] if i >= 0 else "?" for i in base]}
    for p, q in queries.items():
        results[p] = name(similarities(cuts, cut, q, ids), [boxes[i].label for i in q])
    return {
        i: tuple(row)
        for i, row in zip(ids, zip(*results.values(), strict=True), strict=True)
    }


def inspect_stroke(boxes, cuts):
    """Post hoc check. Which cut changes the last digit of the 21 on 86.22?"""
    (i,) = [
        i for i, b in enumerate(boxes) if (b.page, b.row, b.bounds[0]) == (86, 22, 874)
    ]
    for page, q in inventory(boxes)[0].items():
        labels = [boxes[j].label for j in q]
        for j in [*q, i]:
            if "parts" in cuts[j]:
                b = boxes[j]
                print(
                    "right ink",
                    b.page,
                    b.row,
                    b.bounds[0],
                    *[np.count_nonzero(cuts[j][k][1]) for k in (0, "parts")],
                )
        print(page, "right margin on 86.22 by source and target cut", *inv.CUTS)
        for src in inv.CUTS:
            matrices = [
                similarities(cuts, src, q, [i], target_cut=dest) for dest in inv.CUTS
            ]
            right = [margins(v, labels)[0, 1] for v in matrices]
            print(src, np.round(right, 6))
            if src in (0, "parts"):
                print(
                    "right similarity by example",
                    *labels,
                    matrices[0][1, :, 0].round(6),
                )


def report(boxes, cuts, one, twos):
    print(
        "rows", *RULES, "columns hit wrong skip false hit-unchanged available-unchanged"
    )
    _, targets, rest = inventory(boxes)
    for cut in inv.CUTS:
        print("cut", cut)
        for local in (True, False):
            trials = link_trials(boxes, cuts, cut, local)
            print("local" if local else "other")
            for page in (83, 86):
                for kind in ("original", "same", "change"):
                    rows = []
                    for c, (labels, truth, values, guesses, stats) in trials.items():
                        group = (
                            "original"
                            if c.slot is None
                            else "same"
                            if len(set(c.truth)) == 4
                            else "change"
                        )
                        if page != c.page or group != kind:
                            continue
                        rows.append(stats)
                        if cut == 0 and kind == "original":
                            print("queries", *labels, "targets", *truth)
                            print(values.round(5))
                            for rule, g in zip(RULES, guesses, strict=True):
                                print(rule, *(truth[i] if i >= 0 else "-" for i in g))
                    print(page, kind, np.sum(rows, axis=0).tolist())
        pred = readings(boxes, cuts, one, twos, cut)
        print("subset page row x label old from83 from86")
        for i, answers in pred.items():
            b = boxes[i]
            print(
                "main" if i in targets else "more",
                b.page,
                b.row,
                b.bounds[0],
                b.label,
                *answers,
            )
        for key, subset in (
            ("main", targets),
            ("more", [i for i in rest if boxes[i].page != 93]),
            ("93", [i for i in rest if boxes[i].page == 93]),
        ):
            totals = []
            for i in subset:
                b = boxes[i]
                a, u, v = pred[i]
                if b.page == 86:
                    u, v = v, u
                totals.append([x == b.label for x in (a, u, v)])
            print(
                "correct",
                key,
                "old/local/other (93 uses old/83/86)",
                np.sum(totals, axis=0).tolist(),
            )


if __name__ == "__main__":
    data = inv.loc.inputs()
    report(*data)
    inspect_stroke(*data[:2])
