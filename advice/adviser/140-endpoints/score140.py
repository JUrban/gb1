"""Score bars on the proof photographs, lists and an example-transfer replay."""

from dataclasses import replace

import numpy as np

import ends140 as e

# isort: split
import example139 as examples
from joint133 import compile_proofs, joint
from score133 import metrics
from score139 import names


def change(a, b, y):
    changed = a != b
    return int((changed & (b == y)).sum()), int((changed & (b != y)).sum())


def count(a, y):
    return (
        int((a == y).sum()),
        int(((a == 1) & (y == 1)).sum()),
        int(((a == 1) & (y == 0)).sum()),
    )


def proof_scores(skeleton, slots, photos, graph, y, scores, extra):
    proofs = compile_proofs(skeleton, graph, slots)
    conclusions = np.array([k in graph for k, _ in slots])
    print(
        "Linked binary conclusions, true bars",
        int(conclusions.sum() // 2),
        int(y[conclusions].sum()),
    )
    focus = {"51.12a", "50.06b", "49.29d", "51.02b", "51.04b", "51.08b", "51.11b"}
    for mode, variants in (
        ("visual", {n: v > 0 for n, v in scores.items()}),
        ("logic", {n: joint(v, proofs) for n, v in scores.items()}),
    ):
        for name, v in variants.items():
            print(
                mode,
                name,
                metrics(v, y, proofs, np.ones(len(y), dtype=bool)),
                "fixed/harmed",
                change(variants[e.BASE], v, y),
            )
            print(
                "right, real bars found, false bars on conclusions",
                count(v[conclusions], y[conclusions]),
                "elsewhere",
                count(v[~conclusions], y[~conclusions]),
            )
            for p in np.unique(photos):
                idx = photos == p
                print(p, count(v[idx], y[idx]))
        print("site side full cut ref", *variants)
        for i, (k, side) in enumerate(slots):
            if k in focus or any(v[i] != y[i] for v in variants.values()):
                print(
                    k,
                    side,
                    *np.round(extra[i], 3),
                    y[i],
                    *(int(v[i]) for v in variants.values()),
                )


def list_scores(table, scores):
    choices = e.lists.options()["local"]
    modes = {
        "visual": {k: v > 0 for k, v in scores.items()},
        "logic": {k: e.lists.read(choices, v)[0] for k, v in scores.items()},
    }
    y = e.lists.reference(table)[:44]
    for mode, variants in modes.items():
        for name, v in variants.items():
            print(
                "lists",
                mode,
                name,
                e.lists.stats(v, y),
                "fixed/harmed",
                change(variants[e.BASE], v, y),
                "right, found, false",
                count(v, y),
            )


def apply_example(d, key, ask, bars):
    trial = replace(d, bars=bars)
    before = trial.initial()
    after = trial.teach(ask, names(key[ask]))
    return [{k: s for k, s in pred.items() if k != ask} for pred in (before, after)]


def example_scores(slots, photos, scores):
    truth = {}
    out = {k: [{}, {}] for k in scores}
    for photo, d, key in examples.photographs():
        ask = d.rank("recurring")[0][0]
        held = photos == photo
        if [slot for slot, keep in zip(slots, held, strict=True) if keep] != [
            (k, i) for k in d.keys for i in range(2)
        ]:
            raise ValueError("different site order")
        if not np.array_equal(scores[e.BASE][held], d.bars):
            raise ValueError("139 baseline mismatch")
        print("request", ask)
        truth.update({k: s for k, s in key.items() if k != ask})
        for name, values in scores.items():
            for acc, pred in zip(
                out[name], apply_example(d, key, ask, values[held]), strict=True
            ):
                acc.update(pred)
    for i in range(2):
        base = out[e.BASE][i]
        for name, stages in out.items():
            pred = stages[i]
            changes = [k for k in truth if base[k] != pred[k]]
            print(
                ("before", "after")[i],
                name,
                sum(pred[k] == s for k, s in truth.items()),
                "/",
                len(truth),
                "51.12a",
                pred["51.12a"],
                "fixed",
                [k for k in changes if pred[k] == truth[k]],
                "harmed",
                [k for k in changes if base[k] == truth[k]],
            )
    return truth, out


def main():
    skeleton, slots, photos, graph, y, scores, table, trials, extra = e.collect()
    proof_scores(skeleton, slots, photos, graph, y, scores, extra)
    list_scores(table, trials)
    example_scores(slots, photos, scores)


if __name__ == "__main__":
    main()
