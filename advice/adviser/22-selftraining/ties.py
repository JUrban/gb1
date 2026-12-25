"""Evaluator only. Exact ranges over all least-cost alignments with a fixed score."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts/ms1927"), str(ROOT / "advice/adviser/13-choices")]
import word_gain as worker
from compare import folds_data


# A triple is (attainable minimum, scorer path, attainable maximum).
def add(a, b):
    return [x + y for x, y in zip(a, b, strict=True)]


def difference(after, before):
    return [x - y for x, y in zip(after, before[::-1], strict=True)]


def combine(options):
    return [
        [min(v[0] for v in group), group[0][1], max(v[2] for v in group)]
        for group in zip(*options, strict=True)
    ]


def bounds(ref, hyp, weights, infix=True):
    """weights maps (operation, reference index, hypothesis index) to a fixed-size vector of integers."""
    n, m = len(ref), len(hyp)
    cost = [[0] * (m + 1) if infix else list(range(m + 1))]
    for i, w in enumerate(ref, 1):
        row = [i]
        prev = cost[-1]
        for j, h in enumerate(hyp, 1):
            row.append(min(prev[j - 1] + int(w != h), prev[j] + 1, row[-1] + 1))
        cost.append(row)
    best = min(cost[n]) if infix else cost[n][m]
    ends = [(n, j) for j, d in enumerate(cost[n]) if d == best] if infix else [(n, m)]
    # Only visit ancestors of an optimal end. First end and first edge reproduce trace().
    edges = {}
    todo = list(ends)
    while todo:
        i, j = todo.pop()
        if (i, j) in edges:
            continue
        choices = []
        d = cost[i][j]
        if i and j and d == cost[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]):
            kind = "=" if ref[i - 1] == hyp[j - 1] else "s"
            choices.append(((i - 1, j - 1), weights(kind, i - 1, j - 1)))
        if i and d == cost[i - 1][j] + 1:
            choices.append(((i - 1, j), weights("d", i - 1, None)))
        if j and d == cost[i][j - 1] + 1:
            choices.append(((i, j - 1), weights("x", None, j - 1)))
        edges[i, j] = choices
        todo.extend(k for k, _ in choices)
    paths = {}
    zero = [[0, 0, 0] for _ in weights("", None, None)]
    for k in sorted(edges):
        opts = [
            [
                [v + u for v in triplet]
                for triplet, u in zip(paths[prev], delta, strict=True)
            ]
            for prev, delta in edges[k]
        ]
        paths[k] = combine(opts) if opts else zero
    return best, combine([paths[k] for k in ends])


NAMES = (
    "matched",
    "extra",
    "both",
    "X1_only",
    "X1p_only",
    "neither",
    "contrast",
    "intrusions",
)


def one(ref, hyp, x1, x1p, infix=True):
    def weights(op, i, j):
        match = int(op == "=")
        a = int(match and ref[i] in x1)
        b = int(match and ref[i] in x1p)
        bad = int(op in ("s", "x") and hyp[j] in x1p and hyp[j] not in x1)
        return (
            match,
            int(op == "x"),
            a * b,
            a * (1 - b),
            b * (1 - a),
            match - max(a, b),
            b - a,
            bad,
        )

    err, stats = bounds(ref, hyp, weights, infix)
    if infix:
        ops, score = worker.trace(ref, hyp)
        check = [0] * len(NAMES)
        for edge in ops:
            check = add(check, weights(*edge))
        if err != score or check != [t[1] for t in stats]:
            raise ValueError("incompatible scorer path")
    out = dict(zip(NAMES, stats, strict=True))
    out["error"] = [err] * 3
    if out["extra"] != [err - len(ref) + m for m in out["matched"]]:
        raise ValueError("incompatible accounting")
    return out


def aggregate(blocks, x1, x1p, infix=True):
    classes = Counter()
    sums = {}
    changed = Counter()
    expected = None
    for _, r, hyps in blocks:
        if expected is not None and set(hyps) != expected:
            raise ValueError("missing system")
        expected = set(hyps)
        for w in r:
            classes[
                ["neither", "X1_only", "X1p_only", "both"][
                    int(w in x1) + 2 * int(w in x1p)
                ]
            ] += 1
        for name, hyp in hyps.items():
            terms = one(r, hyp, x1, x1p, infix)
            total = sums.setdefault(name, {})
            for k, v in terms.items():
                total[k] = add(total.get(k, [0, 0, 0]), v)
            changed[name] += int(terms["matched"][0] != terms["matched"][2])
    return {
        "blocks": len(blocks),
        "words": sum(classes.values()),
        "classes": dict(classes),
        "measurements": sums,
        "ambiguous_matches": dict(changed),
    }


def example():
    data = []
    for f, rows in folds_data():
        for t, l, _ in rows:
            h = {"first": t["first"], "text": t["best"], "look": l["best"]}
            data.append(
                (
                    t["key"],
                    worker.words(t["ref"]),
                    {k: worker.words(s) for k, s in h.items()},
                )
            )
    out = aggregate(data, set(), set(), False)
    for row in out["measurements"].values():
        for k in NAMES[2:]:
            del row[k]
    del out["classes"]
    return out


def live(sub):
    a = worker.rows_vocab(f"{worker.P}/align/train_p1_11.jsonl")
    b = worker.rows_vocab(f"{worker.P}/align/chain_p1_11.jsonl")
    want = {int(s) for s in worker.LATER.split(",")}
    data = worker.load_blocks(["C", "X1", "X1p"], sub, want)
    if {p for p, _, _ in data} != want or len(data) != len(want):
        raise ValueError("missing or duplicate block")
    out = aggregate(data, a, b)
    # Block 20 lost two markup tokens in def872a. Neither training vocabulary contained them.
    fixed = {"both": 1004, "X1_only": 12, "X1p_only": 40}
    if out["classes"] not in (dict(fixed, neither=362), dict(fixed, neither=364)):
        raise ValueError("wrong labels or block membership")
    m = out["measurements"]
    out["X1p_minus_X1"] = {k: difference(m["X1p"][k], m["X1"][k]) for k in m["X1"]}
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--live", choices=["readings", "readings_layout_layers"])
    opt = p.parse_args()
    print(json.dumps(live(opt.live) if opt.live else example(), indent=2))
