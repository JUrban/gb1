"""Check where the detector looked and which readings changed."""

import numpy as np

import trace141 as t

# isort: split
from check140 import summary
from score140 import change, example_scores, proof_scores


def audit(data, values, heights, hits):
    truth = dict(zip(data.slots, data.y, strict=True))
    for i, b in enumerate(t.e.lists.reference(data.table)[:44]):
        if i != 15:  # 47.13d M, clipped in the original
            truth[list(data.table)[i // 2], i % 2] = b
    bars = {k for k, y in truth.items() if y}
    if not (bars == hits.keys() == heights.keys() and truth.keys() == values.keys()):
        raise ValueError("probe coverage")
    for label, subset in [
        ("proofs", set(data.slots)),
        ("lists", set(values) - set(data.slots)),
        ("all", set(values)),
    ]:
        for tall in [True, False]:
            indices = sorted(k for k in bars & subset if (heights[k] > 20) == tall)
            print(
                label,
                "tall" if tall else "short",
                len(indices),
                "hits raw/open",
                np.sum([hits[k] > 0 for k in indices], axis=0),
            )
        neg = np.array([values[k] for k in subset - bars])
        print(
            label,
            "plain",
            len(neg),
            "any",
            np.sum(neg > 0, axis=0),
            "at least 0.5",
            np.sum(neg >= 0.5, axis=0),
        )
    letters = {}
    for k, s in data.slots:
        letters[k, s] = t.e.terms(data.skeleton[k])[s]
    for k, (_, _, _, form) in list(data.table.items())[:22]:
        for s in (0, 1):
            letters[k, s] = form[1 + s]
    for rounded in [True, False]:
        group = {k for k in values if (letters[k] in "PB") == rounded}
        neg = np.array([values[k] for k in group - bars])
        print(
            "P/B" if rounded else "other",
            "plain",
            len(neg),
            "any",
            np.sum(neg > 0, axis=0),
            "strong",
            np.sum(neg >= 0.5, axis=0),
            "barred",
            len(group & bars),
            "hits",
            np.sum([hits[k] > 0 for k in group & bars], axis=0),
        )
    for k in sorted(values):
        if (
            k in bars
            or k[0] in ("49.29c", "51.12a")
            or k[0] in ("50.12", "50.14")
            or values[k].max() >= 0.5
        ):
            print(
                *k,
                "height",
                heights.get(k, "."),
                "hits",
                hits.get(k, "."),
                "scores",
                values[k].round(3),
            )


def lists(table, trials):
    rules = t.e.lists.options()["local"]
    ref = t.e.lists.reference(table)[:44]
    base = trials[t.e.BASE]
    linked = summary(rules, base, ref)[0]
    for name, v in trials.items():
        pred, ties, worst = summary(rules, v, ref)
        print(
            "lists",
            name,
            "visual",
            t.e.lists.stats(v > 0, ref),
            change(base > 0, v > 0, ref),
            "logic",
            t.e.lists.stats(pred, ref),
            change(linked, pred, ref),
            "ties",
            ties,
            "worst",
            worst,
        )


def run(lines=t.LINES):
    d, values, heights, hits = t.collect(lines)
    audit(d, values, heights, hits)
    proof_scores(d.skeleton, d.slots, d.photos, d.graph, d.y, d.scores, d.extra)
    lists(d.table, d.trials)
    example_scores(d.slots, d.photos, d.scores)


if __name__ == "__main__":
    run()
