"""Compare the eight arguments on p122 with controls in different rows."""

import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import median

import cv2
import numpy as np

from positions81 import CENTERS, ORIGIN

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "57-strokes"))
import ink57  # noqa: E402

METRICS = ("height", "chamfer", "cosine")
BASE = (0, 0, 0)


def window(key, dx=0, dy=0, centers=CENTERS, origin=ORIGIN):
    u, v, _ = centers[key]
    x, y = origin[0] + u + dx, origin[1] + v + dy
    return x - 25, y - 24, x + 25, y + 56


def describe(page, key, level, dx, dy, centers=CENTERS, origin=ORIGIN):
    x, y, u, v = window(key, dx, dy, centers, origin)
    tile = page[y:v, x:u]
    assert tile.shape == (80, 50)
    ink = ink57.threshold(tile, level)
    _, _, stats, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8))
    h = int(stats[1 + np.argmax(stats[1:, 4]), cv2.CC_STAT_HEIGHT])
    return h, ink57.features(tile, level)


def donors(omit_row, label):
    return [k for k, (_, _, c) in CENTERS.items() if k[0] != omit_row and c == label]


def classify(samples, query, omit_row):
    h, feat = query
    distances = {}
    for label in "xy":
        refs = [samples[k] for k in donors(omit_row, label)]
        matches = [ink57.compare(feat, f) for _, f in refs]
        distances[label] = (
            abs(h - median(t for t, _ in refs)),
            min(d for d, _ in matches),
            min(d for _, d in matches),
        )
    return "".join(
        "x" if a < b else "y" if a > b else "?"
        for a, b in zip(distances["x"], distances["y"], strict=True)
    )


def evaluate(page):
    trials = {}
    for setting in product((-0.2, 0, 0.2), (-3, 0, 3), (-3, 0, 3)):
        samples = {k: describe(page, k, *setting) for k in CENTERS}
        trials[setting] = {
            k: (samples[k][0], classify(samples, samples[k], k[0])) for k in CENTERS
        }
    return trials


def report(trials, boxes):
    print("base calls in order", *METRICS)
    print("each count column gives x/y/? over 27 settings")
    print("row role ref full_window_in_row height calls", *METRICS)
    for key, (_, _, c) in CENTERS.items():
        x, y, u, v = window(key)
        lft, top, rgt, bot = boxes[key[0]]
        inside = lft <= x and top <= y and u <= rgt and v <= bot
        counts = []
        for i in range(3):
            votes = Counter(t[key][1][i] for t in trials.values())
            counts.append("/".join(str(votes[p]) for p in "xy?"))
        print(*key, c or "-", int(inside), *trials[BASE][key], *counts)
    for i, name in enumerate(METRICS):
        for c in "xy":
            keys = [k for k in CENTERS if CENTERS[k][2] == c]
            hits = {s: sum(t[k][1][i] == c for k in keys) for s, t in trials.items()}
            print(
                name,
                c,
                f"base {hits[BASE]}/{len(keys)}",
                "range",
                min(hits.values()),
                max(hits.values()),
            )
        for row in (14, 15):
            words = {
                s: "".join(t[row, j][1][i] for j in "abcd") for s, t in trials.items()
            }
            print(
                name,
                row,
                "base",
                words[BASE],
                "all",
                sorted(Counter(words.values()).items()),
            )


def load(number=122):
    cv2.setNumThreads(1)
    src = ink57.ROOT / "annotations"
    records = json.loads((src / "pages_manifest.json").read_text())
    boxes = json.loads((src / "row_boxes.json").read_text())["pages"][str(number)][
        "rows"
    ]
    rec = next(r for r in records if r["page"] == number)
    page = cv2.cvtColor(ink57.from_original(rec), cv2.COLOR_RGB2GRAY)
    return page, boxes


if __name__ == "__main__":
    gray, rows = load()
    report(evaluate(gray), rows)
