"""H84 p. 106 l15. Replay the registered nearest-sign comparison in memory."""

import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "57-strokes"))
from ink57 import compare, features, from_original, threshold  # noqa: E402

# Coordinates in the unscaled RGB strips from 50-substitution/strips50.py.
# Key (page, first line, last line). Value (strip origin, sign boxes).
# Boxes are left, top, right EXCLUSIVE, bottom EXCLUSIVE.
STRIPS = {
    (105, 9, 10): (
        (243, 712),
        {
            "09a": (883, 103, 924, 149),
            "09b": (1221, 115, 1258, 161),
            "10": (1205, 193, 1289, 264),
        },
    ),
    (105, 14, 14): (
        (87, 1382),
        {
            "14a": (759, 83, 800, 130),
            "14b": (1018, 81, 1086, 140),
        },
    ),
    (107, 4, 5): (
        (215, 344),
        {
            "04a": (458, 24, 513, 83),
            "04b": (1556, 118, 1616, 164),
            "05a": (321, 202, 380, 249),
            "05b": (484, 217, 518, 256),
        },
    ),
    (107, 8, 8): ((288, 900), {"08": (1309, 54, 1374, 119)}),
    (106, 6, 6): (
        (325, 654),
        {
            "06a": (366, 81, 426, 128),
            "06b": (1120, 64, 1187, 122),
            "06c": (1421, 71, 1491, 124),
        },
    ),
    (106, 9, 9): (
        (13, 823),
        {
            "09a": (212, 406, 311, 487),
            "09b": (1816, 373, 1879, 416),  # includes the touching stroke, insertion
        },
    ),
    (106, 22, 23): (
        (315, 2444),
        {
            "22": (1275, 49, 1363, 121),
            "23a": (379, 207, 434, 246),
            "23b": (877, 183, 947, 246),
            "23c": (1090, 190, 1132, 236),
        },
    ),
    (106, 15, 17): ((37, 1669), {"15": (641, 82, 721, 161)}),
}
TARGET = "106.15"
LEVELS = (-0.2, 0.0, 0.2)
METRICS = ("chamfer", "cosine")


def boxes():
    for (page, _, _), ((x, y), rects) in STRIPS.items():
        for row, (a, b, c, d) in rects.items():
            yield f"{page}.{row}", page, (a + x, b + y, c + x, d + y)


def read_images(pad=0):
    src = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    pages = {
        r["page"]: cv2.cvtColor(from_original(r), cv2.COLOR_RGB2GRAY)
        for r in src
        if r["page"] in {105, 106, 107}
    }
    return {
        key: pages[p][b - pad : d + pad, a - pad : c + pad]
        for key, p, (a, b, c, d) in boxes()
    }


def label(key):
    if key == TARGET:
        return "?"
    return "u" if key.startswith(("105.", "106.06")) else "n"


def body(gray, level):
    """Describe the same largest 8-connected component as study 57."""
    _, _, stats, _ = cv2.connectedComponentsWithStats(
        threshold(gray, level).astype(np.uint8)
    )
    x, y, w, h, area = map(int, stats[1 + np.argmax(stats[1:, 4])])
    touches = x == 0 or y == 0 or x + w == gray.shape[1] or y + h == gray.shape[0]
    return area / (w * h), touches


def rank(key, bank, feats, metric):
    if TARGET in bank:
        raise ValueError("target cannot be an exemplar")
    nearest = []
    for letter in "nu":
        nearest.append(
            min(
                (compare(feats[key], feats[j])[metric], j)
                for j in bank
                if j != key and label(j) == letter
            )
        )
    (n, _), (u, _) = nearest
    return ("n" if n < u else "u" if u < n else "-"), nearest


def report(images):
    controls = sorted(k for k in images if k.startswith("106.") and k != TARGET)
    adjacent = sorted(k for k in images if not k.startswith("106."))
    for level in LEVELS:
        if level != LEVELS[0]:
            print()
        print(f"Otsu {level:+.1f} contrast")
        feats = {k: features(im, level) for k, im in images.items()}
        density = {k: body(im, level) for k, im in images.items()}
        print("fill (* touches window)")
        for p in ("105", "107", "106"):
            print(
                p,
                " ".join(
                    f"{k[4:]}{label(k)}={f:.3f}{'*' if t else ''}"
                    for k, (f, t) in sorted(density.items())
                    if k.startswith(p)
                ),
            )
        for name, bank in (("adjacent", adjacent), ("same", controls)):
            for metric, method in enumerate(METRICS):
                result = {k: rank(k, bank, feats, metric) for k in [*controls, TARGET]}
                errors = [k for k in controls if result[k][0] != label(k)]
                print(
                    f"{name} {method} {len(controls) - len(errors)}/{len(controls)}",
                    "errors",
                    ",".join(errors) or "-",
                )
                for k in [*controls, TARGET]:
                    pred, near = result[k]
                    print(
                        f"  {k}{label(k)} {pred} "
                        + " ".join(f"{j} {d:.4f}" for d, j in near)
                    )
                distances = [min(result[k][1])[0] for k in controls]
                target = min(result[TARGET][1])[0]
                print(
                    f"  nearest control range {min(distances):.4f}..{max(distances):.4f}",
                    "inside"
                    if min(distances) <= target <= max(distances)
                    else "outside",
                )


if __name__ == "__main__":
    report(read_images())
