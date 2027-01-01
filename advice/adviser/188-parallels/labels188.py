"""Measure the supervision needed to turn a parallel trio into examples."""

from itertools import permutations

import numpy as np

import parallel188 as p

inv = p.inv
NAMES = tuple(permutations(inv.LABELS[:3]))
HINTS = (None, *inv.LABELS[:3])


def assign(values, hint=None):
    """Rows are shuffled boxes, columns are 11, 12, 21. Never see targets."""
    candidates = [r for r in NAMES if hint is None or r[hint[0]] == hint[1]]
    scores = np.array(
        [
            sum(values[i, inv.LABELS.index(x)] for i, x in enumerate(r))
            for r in candidates
        ]
    )
    top = np.flatnonzero(scores >= scores.max() - inv.TOL)
    return candidates[top[0]] if len(top) == 1 else None


def ranked(cuts, q, one, twos, cut, hint):
    """Use each example of 2 alone. Restore input order after the shuffle."""
    order = np.random.default_rng(188).permutation(3)
    shown = [q[i] for i in order]
    pos = None if hint is None else (shown.index(hint[0]), hint[1])
    calls = {}
    masks = [m for i in shown for m in cuts[i].get(cut, cuts[i][0])]
    digits = (
        inv.loc.n.c.a.scores(masks, [one, *twos.values()])
        .mean(axis=0)
        .reshape(3, 2, -1)
    )
    # Relative to 11, only the right digit changes for 12 and the left for 21.
    for k, key in enumerate(twos, 1):
        left, right = (digits[:, :, k] - digits[:, :, 0]).T
        values = np.column_stack([np.zeros(3), right, left])
        answer = assign(values, pos)
        calls[key] = (
            None if answer is None else tuple(answer[i] for i in np.argsort(order))
        )
    return calls


def transfer(boxes, cuts, cut, source):
    queries, targets, rest = p.inventory(boxes)
    q = queries[source]
    groups = [
        [i for i in targets if boxes[i].page != source],
        [i for i in rest if boxes[i].page not in (source, 93)],
        [i for i in rest if boxes[i].page == 93],
    ]
    totals = {None: np.zeros(3, dtype=int)}
    matrices = [p.similarities(cuts, cut, q, ids) for ids in groups]
    for names in NAMES:
        hits = []
        for ids, matrix in zip(groups, matrices, strict=True):
            pred = p.name(matrix, names)
            hits.append(
                sum(b == boxes[i].label for b, i in zip(pred, ids, strict=True))
            )
        totals[names] = np.array(hits)
    return list(map(len, groups)), totals


def report(boxes, cuts, one, twos):
    queries = p.inventory(boxes)[0]
    print("correct pairs: opposite originals, other opposite pairs, page 93")
    for cut in inv.CUTS:
        print("cut", cut)
        for source, q in queries.items():
            truth = tuple(boxes[i].label for i in q)
            choices = {}
            for label in HINTS:
                hint = None if label is None else (q[truth.index(label)], label)
                choices[label] = ranked(cuts, q, one, twos, cut, hint)
            sizes, table = transfer(boxes, cuts, cut, source)
            print(source, "true", *truth, "sizes", sizes)
            if cut == 0:
                for names in NAMES:
                    print(*names, table[names].tolist())
                print(
                    "random",
                    np.mean([table[n] for n in NAMES], axis=0).round(5).tolist(),
                )
            for label, calls in choices.items():
                answer = calls[inv.loc.FIXED]
                print(
                    "given",
                    label,
                    "fixed",
                    answer,
                    table[answer].tolist(),
                    "exact over eight",
                    sum(t == truth for t in calls.values()),
                    "expected hits",
                    np.mean([table[t] for t in calls.values()], axis=0).tolist(),
                )
                if cut == 0:
                    print("misses", [(k, t) for k, t in calls.items() if t != truth])


if __name__ == "__main__":
    report(*inv.loc.inputs())
