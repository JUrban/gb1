"""Compare small hand-located signs on two development pages. No images written."""

import json
import sys
from itertools import product
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "14-reread"))
from geometry import ROOT, from_original

# Rectified coordinates, half-open. Each group gives the strip's top left
# followed by boxes relative to it. The left boundary of 22.09a cuts a join.
CUTS = {
    (22, 145, 861): {
        "07a": (375, 92, 426, 147),
        "08a": (350, 181, 413, 228),
        "09a": (857, 268, 903, 320),
        "07v": (1515, 97, 1567, 142),
        "08v": (1509, 183, 1564, 229),
        "09v": (1682, 299, 1715, 346),
    },
    (28, 257, 124): {"03": (1156, 265, 1238, 332)},
    (28, 81, 1996): {
        "16v": (1839, 164, 1898, 219),
        "18v": (862, 389, 918, 438),
        "19v": (1291, 463, 1344, 508),
        "20v": (1508, 559, 1559, 605),
        "14o": (808, 56, 893, 115),
        "15o": (785, 148, 864, 207),
        "16o": (1106, 230, 1172, 284),
        "18o": (1296, 367, 1355, 411),
        "19o": (833, 484, 901, 537),
        "20o": (550, 616, 615, 673),
    },
}
QUERY = "28.03"
LABEL = {"a": "&", "v": "∨", "o": "○"}


def read():
    records = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    patches = {}
    for rec in records:
        page = rec["page"]
        if page not in {22, 28}:
            continue
        gray = cv2.cvtColor(from_original(rec), cv2.COLOR_RGB2GRAY)
        for (n, x, y), boxes in CUTS.items():
            if page == n:
                for key, (lft, top, rgt, bot) in boxes.items():
                    patches[f"{n}.{key}"] = gray[y + top : y + bot, x + lft : x + rgt]
    assert len(patches) == sum(len(boxes) for boxes in CUTS.values())
    return patches


def points(gray, fraction):
    dark, light = np.percentile(gray, [5, 90])
    mark = (gray < light - fraction * (light - dark)).astype(np.uint8)
    _, labels, stats, _ = cv2.connectedComponentsWithStats(mark)
    largest = 1 + stats[1:, cv2.CC_STAT_AREA].argmax()
    y, x = np.where(labels == largest)
    # Translate and scale each ink extent to [0,1] in each direction.
    xy = np.column_stack([x, y])
    assert np.ptp(xy, axis=0).min() > 3
    return (xy - xy.min(axis=0)) / np.ptp(xy, axis=0)


def chamfer(a, b):
    dist = np.linalg.norm(a[:, None, :] - b[None, :, :], axis=2)
    return float((dist.min(axis=0).mean() + dist.min(axis=1).mean()) / 2)


# Only the three axioms at 28.14–16 furnish the new operation.
SUPPORT = ("28.14o", "28.15o", "28.16o")
PAIRS = (
    ("28.18v", "28.18o"),
    ("28.19o", "28.19v"),
    ("28.20o", "28.20v"),
)


def partition(sites, distance, gallery, constrain):
    """Unlabelled target shapes. Compare two medoids, one per cluster.

    Only after choosing the partition, call the cluster closer on average
    to the known disjunction examples ∨. A tie is an abstention.
    """
    splits = {}
    for tail in product((0, 1), repeat=len(sites) - 1):
        bits = (0, *tail)
        if not any(bits):
            continue
        if constrain:
            # Compare different signs at .18, reverse in .19, then
            # substitute into .19 at .20. No absolute sign name here.
            first, second, last = bits[:2], bits[2:4], bits[4:]
            if first[0] == first[1] or second != first[::-1] or last != second:
                continue
        groups = [
            [s for s, b in zip(sites, bits, strict=True) if b == i] for i in (0, 1)
        ]
        score = sum(min(sum(distance(a, m) for a in g) for m in g) for g in groups)
        d = [
            sum(min(distance(a, k) for k in gallery) for a in g) / len(g)
            for g in groups
        ]
        pattern = "".join("∨" if b == 0 else "○" for b in bits)
        splits[bits] = (score, d, pattern)
    best = sorted(splits.values())
    score, d, pattern = best[0]
    if d[0] == d[1] or (len(best) > 1 and best[1][0] == score):
        pattern = None
    elif d[1] < d[0]:
        pattern = pattern.translate(str.maketrans("∨○", "○∨"))
    return {
        "partitions": len(best),
        "sequence": pattern,
        "cost": round(score, 5),
        "distances to ∨": [round(v, 5) for v in d],
    }


def compare(patches, fraction):
    features = {k: points(gray, fraction) for k, gray in patches.items()}
    bank = [k for k in features if k.startswith("22.")]
    distances = {}

    def distance(site, k):
        pair = tuple(sorted((site, k)))
        if pair not in distances:
            distances[pair] = chamfer(features[site], features[k])
        return distances[pair]

    def retrieve(site, support):
        refs = [k for k in bank + list(support) if k != site]
        best = min(refs, key=lambda k: (distance(site, k), k))
        scores = {}
        for k in refs:
            lab = LABEL[k[-1]]
            scores[lab] = min(scores.get(lab, 1e9), distance(site, k))
        return {
            "nearest": best,
            "choice": LABEL[best[-1]],
            "distance": {k: round(v, 5) for k, v in scores.items()},
        }

    rows = {site: retrieve(site, ()) for site in features}
    # Challenge the disputed sign with the other new mark on the same page.
    rows[QUERY]["with circles"] = retrieve(
        QUERY, [k for k in features if k.endswith("o")]
    )
    # Exploratory transfer after seeing the binary results. No symbol from
    # the paired implications supplies a prototype. Keep tests in ink order.
    transfer = {}
    tests = [s for pair in PAIRS for s in pair]
    for extra in [(), *((k,) for k in SUPPORT), SUPPORT]:
        choices = [retrieve(site, extra) for site in tests]
        transfer[",".join(extra) or "none"] = {
            "sequence": "".join(r["choice"] for r in choices),
            "nearest": [r["nearest"] for r in choices],
        }
    gallery = [k for k in bank if k.endswith("v")]
    return {
        "binary": rows,
        "transfer": transfer,
        "two clusters": partition(tests, distance, gallery, False),
        "proof roles": partition(tests, distance, gallery, True),
    }


def run():
    cv2.setNumThreads(1)
    patches = read()
    return {str(t): compare(patches, t) for t in (0.35, 0.5, 0.65)}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, ensure_ascii=False, sort_keys=True))
