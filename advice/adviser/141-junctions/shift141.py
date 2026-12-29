"""Placement sensitivity with a separate, probe-free scoring path."""

import json
from collections import Counter
from random import Random

import numpy as np

import trace141 as t
from check141 import long_lines

# isort: split
from joint133 import compile_proofs, joint

e = t.e
METHODS = (e.BASE, t.POS, t.OPEN)


def pages():
    ink = e.reader.ink132
    manifest = json.loads((ink.ROOT / "annotations/pages_manifest.json").read_text())
    out = {}
    lines = long_lines(3)
    for r in manifest:
        p = r["page"]
        if p not in (49, 50, 51):
            continue
        masks = list(t.masks(ink.from_original(r)))
        h, w = (s // 2 for s in masks[0].shape)
        ink_small = masks[0][: 2 * h, : 2 * w].reshape(h, 2, w, 2).max(axis=(1, 3)) > 0
        out[p] = (
            ink_small,
            [e.boxes(m) for m in masks],
            [e.boxes(t.horizontal(m, lines)) for m in masks],
        )
    return out


def extract(images, coords, d, seed):
    rng = Random(seed)
    rows = []
    measurements = []
    for k, side in d.slots:
        if side == 0:
            dx, dy = (
                (0, 0) if seed is None else (rng.randint(-5, 5), rng.randint(-5, 5))
            )
        p, u, v = e.point(coords[k], d.skeleton[k], side)
        x, y = u + dx, v + dy
        small, original, opened = images[p]
        rows.append([side, *e.reader.strokes(small, x, y)])
        measurements.append(
            [
                np.mean([e.match(b, x * 2, y * 2) for b in masks])
                for masks in (original, opened)
            ]
        )
    return np.array(rows), np.array(measurements)


def predict(d, clean, x, extra):
    scores = {}
    for name, features in t.design(x, extra).items():
        if name == t.BOTH:
            continue
        logits = np.zeros(len(d.slots))
        for photo in np.unique(d.photos):
            test = d.photos == photo
            logits[test] = e.reader.train_predict(
                clean[name][~test], d.y[~test], features[test]
            )
        scores[name] = np.rint(e.reader.SCALE * logits).astype(np.int64)
    return t.support(scores, extra)


def counts(pred, ref, proofs):
    correct = pred == ref
    return (
        int(correct.sum()),
        int(correct.reshape(-1, 2).all(1).sum()),
        sum(int(correct[g.idx].all()) for g in proofs),
    )


def run():
    d, *_ = t.collect(long_lines(3))
    images = pages()
    coords, _, _ = e.reader.logic132.read()
    x0, z0 = extract(images, coords, d, None)
    clean = t.design(x0, z0)
    check = predict(d, clean, x0, z0)
    for name in METHODS:
        np.testing.assert_array_equal(check[name], d.scores[name])
    print("Zero shift matched", METHODS)
    proofs = compile_proofs(d.skeleton, d.graph, d.slots)
    results = {mode: {k: [] for k in METHODS} for mode in ("visual", "logic")}
    for seed in range(141000, 141100):
        scores = predict(d, clean, *extract(images, coords, d, seed))
        for name in METHODS:
            a = scores[name]
            results["visual"][name].append(counts(a > 0, d.y, proofs))
            results["logic"][name].append(counts(joint(a, proofs), d.y, proofs))
    for mode, methods in results.items():
        for name, rows in methods.items():
            print(
                mode,
                name,
                "mean, min, max (terms, formulas, proofs)",
                np.mean(rows, 0),
                np.min(rows, 0),
                np.max(rows, 0),
            )
        for name in METHODS[:2]:
            gain = np.array(methods[t.OPEN]) - np.array(methods[name])
            print(
                mode,
                "opened vs",
                name,
                "paired wins ties losses",
                (gain > 0).sum(0),
                (gain == 0).sum(0),
                (gain < 0).sum(0),
            )
            print("term difference", sorted(Counter(map(int, gain[:, 0])).items()))


if __name__ == "__main__":
    run()
