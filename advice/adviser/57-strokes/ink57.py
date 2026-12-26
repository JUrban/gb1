"""Measure hand-located signs directly on development photos, no files written."""

import json
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "14-reread"))
from geometry import from_original

# Origins in the projective page view and windows relative to local contact strips.
# A label here is the spelling in the transcription. No target labels used to classify.
WINDOWS = {
    24: (
        (4, 1675),
        "f",
        {
            "20": (510, 100, 571, 190),
            "21": (1395, 235, 1474, 333),
            "22a": (1195, 330, 1280, 424),
            "22b": (1400, 336, 1479, 436),
        },
    ),
    51: (
        (311, 2386),
        "f",
        {
            "27a": (75, 35, 157, 138),
            "27b": (427, 51, 509, 159),
            "27c": (859, 54, 938, 162),
        },
    ),
    30: (
        (223, 1233),
        "F",
        {
            "08": (703, 38, 802, 125),
            "09": (349, 183, 453, 265),
            "10": (349, 334, 451, 420),
        },
    ),
    102: ((1088, 2309), "F", {"18a": (612, 23, 710, 97), "18b": (709, 47, 804, 111)}),
    121: ((227, 751), None, {"07": (960, 26, 1049, 107), "14": (279, 751, 368, 844)}),
    122: ((298, 1800), None, {"11a": (288, 27, 373, 119), "11b": (756, 39, 834, 134)}),
    123: ((213, 1951), None, {"18": (667, 615, 751, 698)}),
}
STARTS = {
    11: [(1390, 317), (1476, 316), (1576, 318)],
    12: [(1361, 400), (1456, 410), (1547, 405)],
    13: [(1389, 514), (1487, 517)],
}


def threshold(gray, level):
    t, _ = cv2.threshold(gray, 0, 255, cv2.THRESH_OTSU)
    dark = gray <= t
    if dark.all() or not dark.any():
        raise ValueError("no contrast")
    return gray <= t + level * (gray[~dark].mean() - gray[dark].mean())


def span(ink, x, y, width):
    """Track each stroke in a fixed-slope band. Return its vertical extent."""

    def edge(sign):
        last = 0
        for i in range(80):
            u, v = round(x - 0.5 * sign * i), y + sign * i
            if ink[v, u - width : u + width + 1].any():
                last = i
            if i - last > 2:
                return last
        return None  # right or left censored, often picks up the next line

    a, b = edge(-1), edge(1)
    return None if a is None or b is None else 1 + a + b


def lengths(gray):
    out = []
    for level in [-0.2, 0, 0.2]:
        ink = threshold(gray, level)
        for w in (6, 9, 12):
            heights = [
                [span(ink, x, y, w) for x, y in seeds] for seeds in STARTS.values()
            ]
            out.append(
                {
                    "level": level,
                    "half_width": w,
                    "heights": heights,
                    "longest": [unique_extreme(h, max) for h in heights],
                    "shortest": [unique_extreme(h, min) for h in heights],
                }
            )
    return out


def unique_extreme(heights, fn):
    if None in heights:
        return None
    v = fn(heights)
    return heights.index(v) + 1 if heights.count(v) == 1 else None


def features(gray, level):
    ink = threshold(gray, level)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8))
    if n < 2:
        raise ValueError("no ink")
    i = 1 + np.argmax(stats[1:, 4])
    x, y, w, h = stats[i, :4]
    src = (labels[y : y + h, x : x + w] == i).astype(np.float32)
    scale = 48 / max(w, h)
    small = cv2.resize(
        src, (round(w * scale), round(h * scale)), interpolation=cv2.INTER_AREA
    )
    a, b = small.shape
    top, left = (64 - a) // 2, (64 - b) // 2
    canvas = np.zeros((64, 64), np.float32)
    canvas[top : top + a, left : left + b] = small
    mask = canvas >= 0.5
    if not mask.any():
        raise ValueError("empty mask")
    dist = cv2.distanceTransform(
        (~mask).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE
    )
    blurred = cv2.GaussianBlur(canvas, (0, 0), 1.5).ravel()
    return mask, dist, blurred / np.linalg.norm(blurred)


def compare(a, b):
    m, d, u = a
    n, e, v = b
    return (float((d[n].mean() + e[m].mean()) / 2), float(1 - u @ v))


def nearest(images, labels, level):
    feats = {k: features(img, level) for k, img in images.items()}
    scores = {}
    for i, metric in enumerate(("chamfer", "cosine")):
        correct = Counter()
        errors = []
        queries = {}
        for key, val in feats.items():
            neighbors = {}
            for cls in ("F", "f"):
                choices = [
                    (compare(val, other)[i], k)
                    for k, other in feats.items()
                    if labels[k] == cls and k.split(".")[0] != key.split(".")[0]
                ]
                neighbors[cls] = min(choices)
            pred = min(neighbors, key=lambda s: neighbors[s][0])
            if labels[key] is None:
                queries[key] = {
                    "closest": pred,
                    **{c: [k, round(d, 4)] for c, (d, k) in neighbors.items()},
                }
            elif labels[key] == pred:
                correct[pred] += 1
            else:
                errors.append(key)
        scores[metric] = {
            "controls_correct": correct,
            "control_errors": errors,
            "queries": queries,
        }
    return {"level": level, **scores}


def run():
    cv2.setNumThreads(1)
    manifest = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    pages = {m["page"]: m for m in manifest}

    def original(p):
        return cv2.cvtColor(from_original(pages[p]), cv2.COLOR_RGB2GRAY)

    strips = lengths(original(9)[1223:1821, 176:1839])
    images, labels = {}, {}
    for p, ((x, y), kind, areas) in WINDOWS.items():
        page = original(p)
        for r, (a, b, c, d) in areas.items():
            k = f"{p}.{r}"
            images[k] = page[y + b : y + d, x + a : x + c].copy()
            labels[k] = kind
    return {
        "strokes": strips,
        "letters": [nearest(images, labels, t) for t in [-0.2, 0, 0.2]],
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
