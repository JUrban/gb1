"""Post-score controls for ordering, target centre error and one-sided evidence."""

import json
from collections import Counter
from random import Random

import numpy as np

import ends140 as e
from score140 import example_scores, proof_scores

# isort: split
from cases134 import FOUR, best


def support(scores, extra):
    original = scores[e.BASE]
    larger = np.maximum(original, scores[e.FULL])
    return {
        e.BASE: original,
        "positive": np.where(extra[:, 0] > 0, larger, original),
        "max": larger,
    }


def summary(local, values, ref):
    groups = [
        best(choices, values[a:b])
        for a, b, choices in ((0, 8, FOUR), (8, 16, FOUR), (16, 44, local))
    ]
    pred = np.concatenate([g[0] for g in groups])
    ties = tuple(len(g) for g in groups)
    worst = sum(
        (g == r).sum(axis=1).min()
        for g, r in zip(groups, (ref[:8], ref[8:16], ref[16:]), strict=True)
    )
    return pred, ties, int(worst)


def masks_and_boxes():
    """Compute full-page components once for the jittered target sites."""
    ink = e.reader.ink132
    pages = {}
    for rec in json.loads((ink.ROOT / "annotations/pages_manifest.json").read_text()):
        p = rec["page"]
        if p in (47, 48):
            darkness = ink.darkness(ink.from_original(rec))
            raw = ink.ink_mask(darkness)
            boxes = [e.boxes(raw), *(e.boxes(darkness > t) for t in e.LEVELS)]
            h, w = (s // 2 for s in raw.shape)
            mask = raw[: 2 * h, : 2 * w].reshape(h, 2, w, 2).max(axis=(1, 3)) > 0
            pages[p] = mask, boxes
    return pages


def shifted(pages, table, seed):
    """Use identical crops for both versions of the detector."""
    rng = Random(seed)
    rows, extra, idx = [], [], []
    for i, (k, (p, x, y, form)) in enumerate(list(table.items())[:22]):
        if seed is not None:
            x += rng.randint(-5, 5)
            y += rng.randint(-5, 5)
        mask, boxes = pages[p]
        for side in (0, 1):
            if (k, side) == ("47.13d", 1):
                continue
            _, u, v = e.point((p, x, y), form, side)
            idx.append(2 * i + side)
            rows.append([side, *e.reader.strokes(mask, u, v)])
            extra.append(np.mean([e.match(b, 2 * u, 2 * v) for b in boxes]))
    x = np.array(rows)
    return idx, {
        e.BASE: x,
        e.FULL: np.column_stack((x, extra)),
        e.ENDS: np.column_stack((x[:, 0], extra)),
    }


def check_lists(table, src, photos, y, trials):
    local = e.lists.options()["local"]
    ref = e.lists.reference(table)[:44]
    for name, values in {"plain_first": np.zeros(44, dtype=int), **trials}.items():
        pred, ties, worst = summary(local, values, ref)
        print(name, "ties", ties, "first", int((pred == ref).sum()), "worst", worst)
    pages = masks_and_boxes()
    idx, clean = shifted(pages, table, None)
    for k, v in clean.items():
        np.testing.assert_array_equal(e.transfer(src[k], y, photos, v, idx), trials[k])
    outcomes = {k: [] for k in clean}
    for seed in range(140000, 140100):
        idx, features = shifted(pages, table, seed)
        for k, v in features.items():
            scores = e.transfer(src[k], y, photos, v, idx)
            pred, ties, worst = summary(local, scores, ref)
            outcomes[k].append(
                (
                    (pred == ref).sum(),
                    worst,
                    int(ties == (1, 1, 1)),
                    ((scores > 0) == ref).sum(),
                )
            )
    for k, results in outcomes.items():
        right, worst, unique, _ = np.array(results).T
        print(
            k,
            "mean first / worst / unique rate / independent",
            np.mean(results, axis=0),
            "perfect and uniquely perfect",
            sum(right == 44),
            sum((right == 44) & (unique == 1)),
            "minimum worst",
            worst.min(),
        )
    gains = np.array(outcomes[e.FULL])[:, 0] - np.array(outcomes[e.BASE])[:, 0]
    print("full minus original paired", sorted(Counter(map(int, gains)).items()))


def main():
    d = e.collect()
    merged = support(d.scores, d.extra)
    proof_scores(d.skeleton, d.slots, d.photos, d.graph, d.y, merged, d.extra)
    check_lists(d.table, d.src, d.photos, d.y, d.trials)
    example_scores(d.slots, d.photos, merged)


if __name__ == "__main__":
    main()
