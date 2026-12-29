"""Does the long inference line fool the peak test? Keep all proof links frozen."""

import numpy as np

from contrast135 import decode
from score135 import SCALE, logic132, metrics, readings

# isort: split
from reader133 import ink132, strokes


def fit(ink, x, y):
    cols = np.arange(-45, 46)
    distances = np.arange(9, 36)
    slopes = np.arange(-4, 5)
    rise = np.rint(slopes[:, None] * cols / 50).astype(int)
    row = y - distances[:, None, None] + rise
    hits = ink[row[..., None] + np.arange(-2, 3), x + cols[:, None]]
    support = hits.any(axis=-1).sum(axis=-1)
    score = 100 * support + hits[..., 2].sum(axis=-1)
    i, j = np.unravel_index(score.argmax(), score.shape)
    return int(support[i, j]), int(distances[i]), int(slopes[j])


def suppress(ink, x, y, dist, slope, shift):
    out = ink.copy()
    cols = np.arange(-95, 96)
    cols = cols[(x + cols >= 0) & (x + cols < ink.shape[1])]
    row = y - dist + shift + np.rint(slope * cols / 50).astype(int)
    rows = row[:, None] + np.arange(-2, 3)
    if rows.min() < 0 or rows.max() >= out.shape[0]:
        raise ValueError("window outside image")
    out[rows, x + cols[:, None]] = False
    return out


def measure(slots, skeleton, peak):
    coords, _, _ = logic132.read()
    images = ink132.images(coords)
    fitted = {k: fit(images[p], x, y) for k, (p, x, y) in coords.items()}
    hits = {k: row[0] for k, row in fitted.items()}
    if hits != {k: ink132.evidence(images[p], x, y) for k, (p, x, y) in coords.items()}:
        raise ValueError("unexpected line scores")
    barred = ink132.detected(hits)
    after = {}
    for shift in (0, -8, 8):
        values = peak.copy()
        for i, (k, side) in enumerate(slots):
            if k not in barred:
                continue
            page, x, y = coords[k]
            _, dist, slope = fitted[k]
            ink = suppress(images[page], x, y, dist, slope, shift)
            offsets = (-43, 44) if skeleton[k][1] == ">" else (-27, 41)
            values[i] = round(SCALE * max(strokes(ink, x + offsets[side], y)))
        after[shift] = values
    # Two candidates without any premise above do not define steps.
    links = logic132.links(coords, barred)
    raw = after[0].copy()
    for values in after.values():
        for i, (k, _) in enumerate(slots):
            if k not in links:
                values[i] = peak[i]
    return set(links), after, raw


def main():
    slots, skeleton, _, proofs, groups, kinds, peak, _, pred, y = readings()
    barred, after, raw = measure(slots, skeleton, peak)
    print(
        "All line candidates before requiring premises",
        metrics(decode(groups, raw)[0], y, proofs, np.ones(len(y), dtype=bool)),
    )
    print("Detected rules", len(barred))
    base = pred["local"]
    for shift, values in after.items():
        v = decode(groups, values)[0]
        print("shift", shift, metrics(v, y, proofs, np.ones(len(y), dtype=bool)))
        changed = v != base
        print(
            "terms fixed, harmed",
            (changed & (v == y)).sum(),
            (changed & (v != y)).sum(),
        )
        contrast = kinds == "contrast"
        hybrid = np.where(contrast, v, pred["trained"])
        revised = hybrid != pred["trained"]
        print(
            "contrast groups correct",
            sum(
                int((v[g.indices] == y[g.indices]).all())
                for g in groups
                if g.kind == "contrast"
            ),
            "replace trained, fix/harm",
            (revised & (hybrid == y)).sum(),
            (revised & (hybrid != y)).sum(),
        )
        for g in groups:
            if g.kind != "contrast":
                continue
            if changed[g.indices].any() or g.proof == "50.05a":
                print(
                    "right before and after",
                    bool((base[g.indices] == y[g.indices]).all()),
                    bool((v[g.indices] == y[g.indices]).all()),
                    *(
                        f"{slots[i][0]}.{slots[i][1]} {peak[i] / SCALE:.4f}->{values[i] / SCALE:.4f}"
                        for i in g.indices
                    ),
                )


if __name__ == "__main__":
    main()
