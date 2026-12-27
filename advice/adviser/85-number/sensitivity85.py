"""Exploratory only. Vary crop padding and delete one reference at a time."""

from collections import Counter

import cv2
import numpy as np

from number85 import (
    LEVELS,
    METRICS,
    TARGET,
    body,
    boxes,
    features,
    label,
    rank,
    read_images,
    threshold,
)


def component(gray):
    _, _, stats, _ = cv2.connectedComponentsWithStats(
        threshold(gray, 0).astype(np.uint8)
    )
    x, y, w, h, area = map(int, stats[1 + np.argmax(stats[1:, 4])])
    a, b, c, d = next(rect for k, _, rect in boxes() if k == TARGET)
    pad = (gray.shape[1] - (c - a)) // 2
    if gray.shape != (d - b + 2 * pad, c - a + 2 * pad):
        raise ValueError("expected symmetric padding")
    return (a - pad + x, b - pad + y, w, h, area)


def evaluate(images):
    controls = sorted(k for k in images if k.startswith("106.") and k != TARGET)
    adjacent = sorted(k for k in images if not k.startswith("106."))
    votes = {k: [] for k in [*controls, TARGET]}
    print("target x y width height area at Otsu", *component(images[TARGET]))
    for level in LEVELS:
        print(f"level {level:+.1f}")
        feats = {k: features(im, level) for k, im in images.items()}
        fill = {k: body(im, level)[0] for k, im in images.items()}
        print(
            "fill control max, target",
            f"{max(fill[k] for k in controls):.3f}",
            f"{fill[TARGET]:.3f}",
        )
        for name, bank in (("adjacent", adjacent), ("same", controls)):
            for metric, method in enumerate(METRICS):
                for k in votes:
                    votes[k].append(rank(k, bank, feats, metric)[0])
                baseline = votes[TARGET][-1]
                flips = [
                    remove
                    for remove in bank
                    if rank(TARGET, [k for k in bank if k != remove], feats, metric)[0]
                    != baseline
                ]
                print(
                    name,
                    method,
                    baseline,
                    "switches upon deletion of",
                    ",".join(flips) or "-",
                )
    print("n u tie (same observations reused)")
    for k, preds in votes.items():
        counts = Counter(preds)
        print(k + label(k), *(counts[letter] for letter in "nu-"))
    return votes


if __name__ == "__main__":
    for pad in (0, 3):
        print("padding", pad)
        evaluate(read_images(pad))
