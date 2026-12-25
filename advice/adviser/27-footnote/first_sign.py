"""One diagnostic outline from the development case. No 1927 text input."""

import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "26-connectives"))
from match import describe, rank

from divide import components, ink_mask, segment_page


def probe(page, index):
    cv2.setNumThreads(1)
    seg = segment_page(np.asarray(Image.open(page).convert("RGB")))
    labels, stats, _, _ = components(ink_mask(seg["darkness"]))
    x, y, w, h, n = stats[161].tolist()
    if [x, y, w, h, n] != [1496, 1338, 58, 24, 444]:
        raise ValueError("check page registration")
    with np.load(index) as f:
        q = describe(labels[y : y + h, x : x + w] == 161, float(seg["scale"]))
        r = rank(q, f["keys"], f["names"], f["x"])
    return {k: r.get(k) for k in dict.fromkeys(list(r)[:5] + ["bei"])}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("page", type=Path)
    ap.add_argument("index", type=Path)
    args = ap.parse_args()
    print(json.dumps(probe(args.page, args.index), indent=2))
