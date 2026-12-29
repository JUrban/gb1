"""Rank whole expressions before consulting either archived reviewer."""

import sys
from dataclasses import dataclass
from itertools import product
from pathlib import Path

import numpy as np
from scipy.special import expit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "135-contrast"))
from score135 import SCALE, compile_proofs, inputs, joint, logic132, partition, terms

# isort: split
from reader133 import ink132, strokes, train_predict


@dataclass
class Study:
    keys: list
    skeleton: dict
    groups: list
    proofs: list
    photos: np.ndarray
    scores: np.ndarray
    initial: np.ndarray
    y: np.ndarray


def features(coords, skeleton, slots, x):
    images = ink132.images(coords)
    shifts = list(product((-5, 0, 5), repeat=2))
    shifted = np.repeat(x[:, None, :], len(shifts), axis=1)
    for i, (key, side) in enumerate(slots):
        page, cx, cy = coords[key]
        dx = ((-43, 44) if skeleton[key][1] == ">" else (-27, 41))[side]
        for j, (a, b) in enumerate(shifts):
            if (a, b) != (0, 0):
                shifted[i, j, 1:] = strokes(images[page], cx + dx + a, cy + b)
    return shifted


def predict(shifted, y, photos):
    scores = np.zeros(shifted.shape[:2], dtype=np.int64)
    for photo in np.unique(photos):
        hold = photos == photo
        test = shifted[hold].reshape(-1, shifted.shape[-1])
        z = train_predict(shifted[~hold, 4], y[~hold], test)
        scores[hold] = np.rint(SCALE * z.reshape(-1, shifted.shape[1])).astype(np.int64)
    return scores


def collect():
    coords, labels, _ = logic132.read()
    skeleton = {k: s.upper() for k, s in labels.items()}
    slots, x, photos, graph = inputs(coords, skeleton)
    keys = [k for k, side in slots if side == 0]
    if slots != [(k, i) for k in keys for i in range(2)]:
        raise ValueError("need adjacent term pairs")
    proofs = compile_proofs(skeleton, graph, slots)
    groups = [g for g in partition(proofs, photos) if g.kind != "fixed"]
    y = np.array([int(terms(labels[k])[side].islower()) for k, side in slots])
    scores = predict(features(coords, skeleton, slots, x), y, photos)
    initial = joint(scores[:, 4], proofs)
    return Study(keys, skeleton, groups, proofs, photos, scores, initial, y)


def weights(g, scores):
    # Signed evidence for reversing the first legal orientation.
    z = (1 - 2 * g.bits)[:, None] * scores[g.indices]
    nominal = z[:, 4].sum()
    expr = g.indices // 2
    sums = np.array([0], dtype=np.int64)
    for k in np.unique(expr):
        by_shift = z[expr == k].sum(axis=0)
        sums = (sums[:, None] + by_shift).ravel()
    return (
        len(expr) * expit(-abs(nominal) / SCALE),
        len(expr) * np.mean((sums > 0) != (nominal > 0)),
    )


def greedy(n, groups, priority, eligible=None):
    touches = [set() for _ in range(n)]
    for j, g in enumerate(groups):
        for i in g.indices:
            touches[i // 2].add(j)
    order = []
    remaining = set(range(n)) if eligible is None else set(eligible)
    covered = set()
    while remaining:

        def value(i):
            return sum(priority[j] for j in sorted(touches[i] - covered)), -i

        i = max(remaining, key=value)
        remaining.remove(i)
        order.append(i)
        covered.update(touches[i])
    return order


def queues(groups, scores, eligible=None):
    n = len(scores) // 2
    independent = expit(-np.abs(scores[:, 4]) / SCALE).reshape(n, 2).sum(axis=1)
    proof, shift = zip(*(weights(g, scores) for g in groups), strict=True)
    ink = np.argsort(-independent, kind="stable").tolist()
    return {
        "ink": ink if eligible is None else [i for i in ink if i in eligible],
        "proof": greedy(n, groups, proof, eligible),
        "shift": greedy(n, groups, shift, eligible),
    }


if __name__ == "__main__":
    data = collect()
    for method, order in queues(data.groups, data.scores).items():
        print(method, *[data.keys[i] for i in order[:12]])
