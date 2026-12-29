"""Compare two handwritten sides of a sequent across photographs."""

import json
import sys

import cv2
import numpy as np

from proof137 import HERE, ROOT, ROWS

sys.path.insert(0, str(HERE.parent / "14-reread"))
from geometry import from_original
from ink import darkness, ink_mask


def photos():
    manifest = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    chosen = [r for r in manifest if r["page"] in (43, 44)]
    if len(chosen) != 2 or chosen[0]["photo"] == chosen[1]["photo"]:
        raise ValueError("need two different photographs")
    cv2.setNumThreads(1)
    return {r["page"]: ink_mask(darkness(from_original(r))) > 0 for r in chosen}


def overlap(image):
    """Proportion of the smaller ink count observed inside both row boxes."""
    rec = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]["044"]
    if tuple(rec["size"]) != image.shape[::-1]:
        raise ValueError("size mismatch")
    boxes = rec["rows"]

    def count(box):
        l, t, r, b = box
        return int(image[t:b, l:r].sum())

    out = {}
    for i in range(1, 17):
        a, b = boxes[i : i + 2]
        joint = tuple(
            op(x, y) for op, x, y in zip((max, max, min, min), a, b, strict=True)
        )
        common = count(joint)
        out[i] = (common, count(a), count(b), common / min(count(a), count(b)))
    return out


def boxes(source_only=False):
    pairs = {}
    for line in (HERE / "boxes.txt").read_text().splitlines():
        if line and not line.startswith("#"):
            key, *bounds = line.split()
            pairs[key] = tuple(map(int, bounds))
            if source_only and len(pairs) == 7:
                break
    expected = ["43.15L", "43.16L", "43.17L", "43.18", "43.15R", "43.16R", "43.17R"] + [
        f"44.{i:02}" for i in ROWS
    ]
    if source_only:
        expected = expected[:7]
    if list(pairs) != expected:
        raise ValueError("unexpected ordering")
    return pairs


def feature(tile):
    y, x = np.where(tile)
    if not len(x):
        raise ValueError("empty crop")
    ink = tile[y.min() : y.max() + 1, x.min() : x.max() + 1].astype(np.float64)
    a = cv2.resize(ink, (64, 32), interpolation=cv2.INTER_AREA)
    a = cv2.GaussianBlur(a, (0, 0), 1.5)
    return a.ravel() / np.linalg.norm(a), ink.shape[1]


def similarities(images):
    left, right, width = [], [], []
    for name, (x0, x1, x2, x3, y0, y1) in boxes().items():
        im = images[int(name[:2])]
        a, w = feature(im[2 * y0 : 2 * y1, 2 * x0 : 2 * x1])
        b, _ = feature(im[2 * y0 : 2 * y1, 2 * x2 : 2 * x3])
        left.append(a)
        right.append(b)
        width.append(w)
    # Rows are target uses, columns are labelled source examples.
    L, R = (np.array(side[7:]) @ np.array(side[:7]).T for side in (left, right))
    w = np.array(width)
    return {
        "width": -np.abs(np.log(w[7:, None] / w[None, :7])),
        "left": L,
        "right": R,
        "both": L + R,
    }
