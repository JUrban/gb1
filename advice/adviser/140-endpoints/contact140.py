"""Trace three manually pointed pixels after scoring. No detector uses these points."""

import json

import cv2
import numpy as np

from ends140 import LEVELS, reader

POINTS = {
    49: {"49.29d": (1935, 2538), "49.32": (1880, 2706)},
    51: {"51.02b": (1238, 134)},
}


def main():
    ink = reader.ink132
    cv2.setNumThreads(1)
    manifest = json.loads((ink.ROOT / "annotations/pages_manifest.json").read_text())
    print("address, threshold, left, top, width, height, area")
    for page, points in POINTS.items():
        rec = next(v for v in manifest if v["page"] == page)
        d = ink.darkness(ink.from_original(rec))
        for level in (None, *LEVELS):
            mask = ink.ink_mask(d) if level is None else (d > level).astype(np.uint8)
            _, ids, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
            for name, (x, y) in points.items():
                i = ids[y, x]
                if not i:
                    raise ValueError(f"Missing stroke at {name}")
                print(name, level or "hysteresis", *stats[i])


if __name__ == "__main__":
    main()
