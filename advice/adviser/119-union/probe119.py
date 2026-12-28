"""Which individual signs reached which input strip? Local camera replay only."""

import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path

import cv2

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / k) for k in ("103-rows", "106-transfer")]
import optics103 as optics
import pool106 as photos

# Coordinates are on the unpadded rectified left leaf.
# The point indicates where the pen stroke above the lower group ends.
POINTS = {
    "earlier_S": (707, 1522),
    "earlier_P": (968, 1680),
    "upper_P": (956, 2363),
    "upper_R_in_P": (1095, 2368),
    "attachment": (1191, 2384),
    "upper_and": (1240, 2377),
    "upper_R_last": (1371, 2365),
    "lower_and": (1087, 2506),
    "lower_S": (1198, 2502),
    "lower_R": (1287, 2511),
}


def affected(page, x, y):
    _, region, disk = optics.nearest(page.seg, x, y)

    def effect(erase):
        return {
            j: e.strip
            for j in range(len(page.rows))
            if (e := page.strip(j).remove(*erase)).hit
        }

    return effect(region), effect(disk)


def count(page, x, y):
    out = [Counter(), Counter()]
    for dx, dy in product((-10, 0, 10), repeat=2):
        for tally, contacts in zip(out, affected(page, x + dx, y + dy), strict=True):
            tally[",".join(map(str, sorted(contacts))) or "none"] += 1
    c, d = affected(page, x, y)
    return {"component": c, "disk": d, "component_grid": out[0], "disk_grid": out[1]}


def probe():
    cv2.setNumThreads(1)
    rgb = photos.camera("IMG_1115_L")
    if rgb.shape[:2] != (2800, 2231):
        raise ValueError("rectification changed")
    page = optics.Page(rgb)
    return {
        "rows": len(page.rows),
        "positions": {k: count(page, *pt) for k, pt in POINTS.items()},
    }


if __name__ == "__main__":
    print(json.dumps(probe(), sort_keys=True, indent=2))
