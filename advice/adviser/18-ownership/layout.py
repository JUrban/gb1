"""Measure repeated presentation in padded colour strips. Geometry only."""

import argparse
import itertools
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from reconstruct import PAGES, ROOT, mapping

sys.path.insert(0, str(ROOT))
from lines import line_image
from pipeline import PAD_X, PAD_Y
from segment import segment_page


def read(path):
    cv2.setNumThreads(1)
    rgb = np.asarray(Image.open(path).convert("RGB"))
    seg = segment_page(rgb)
    rows = {
        i: l for i, l in enumerate(seg["lines"]) if line_image(seg, l)[0] is not None
    }
    return rgb, seg, rows


def rect(l):
    return [int(l.x0), int(l.y0), int(l.x1), int(l.y1)]


def valid(rows, js):
    actual = {int(l["line"]): l["bbox"] for l in js["lines"]}
    return actual == {i: rect(l) for i, l in rows.items()}


def presentation(rows, stats, scale, size, padx=PAD_X, pady=PAD_Y):
    w, h = size
    owner = {c: i for i, l in rows.items() for c in l.cc}
    if len(owner) != sum(len(l.cc) for l in rows.values()):
        raise ValueError("component assigned twice")
    mass = 0
    repeat = 0
    copies = 0
    visible = {}
    for c, i in owner.items():
        x, y, a, b, area = map(int, stats[c])
        if area < 0.1 * scale**2 or max(a, b) < 0.5 * scale:
            continue
        if not (0 <= x < x + a <= w and 0 <= y < y + b <= h):
            raise ValueError("component outside page")
        shown = {
            j
            for j, l in rows.items()
            if l.x0 - padx <= x
            and l.y0 - pady <= y
            and x + a <= l.x1 + padx
            and y + b <= l.y1 + pady
        }
        if i not in shown:
            raise ValueError("assigned component outside its row")
        visible[c] = shown
        mass += area
        copies += area * (len(shown) - 1)
        if len(shown) > 1:
            repeat += area
    return owner, visible, mass, repeat, copies


def geometry(rows, stats, scale, size, padx=PAD_X, pady=PAD_Y):
    w = size[0]
    owner, visible, mass, repeat, copies = presentation(
        rows, stats, scale, size, padx, pady
    )
    pairs = []
    for i, j in itertools.combinations(sorted(rows), 2):
        both = [
            c for c, s in visible.items() if owner[c] in (i, j) and i in s and j in s
        ]
        if len(both) < 3:
            continue
        r = stats[both]
        x, y = r[:, :2].min(axis=0)
        right, bottom = (r[:, :2] + r[:, 2:4]).max(axis=0)
        if right - x < 5 * scale:
            continue
        pairs.append(
            {
                "rows": [i, j],
                "owned": [sum(owner[c] == k for c in both) for k in (i, j)],
                "box": [int(x), int(y), int(right), int(bottom)],
                "right": bool(right >= 0.75 * w),
                "area": int(r[:, 4].sum()),
            }
        )
    return {
        "repeated": repeat,
        "assigned": mass,
        "extra": copies,
        "fraction": round(repeat / mass, 5) if mass else None,
        "pairs": pairs,
    }


def measure(job):
    idx, path, check = job
    rgb, seg, rows = read(path)
    if list(rows) != list(range(len(rows))):
        raise ValueError(f"nonconsecutive line IDs at {idx}")
    if check and not valid(rows, json.loads(check.read_text())):
        raise ValueError(f"line rectangles differ at manuscript page {idx}")
    scale = float(seg["scale"])
    size = rgb.shape[1::-1]
    normal = geometry(rows, seg["stats"], scale, size)
    no_pad = geometry(rows, seg["stats"], scale, size, 0, 0)
    return str(idx), {
        "size": size,
        "rows": len(rows),
        "scale": scale,
        **normal,
        "no_pad_fraction": no_pad["fraction"],
        "no_pad_repeated": no_pad["repeated"],
        "no_pad_pairs": len(no_pad["pairs"]),
    }


def results(folder, jobs, check=None):
    names = mapping()
    batch = [
        (p, folder / f"p{p:03d}.png", check / (names[p] + ".json") if check else None)
        for p in PAGES
    ]
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        pages = dict(pool.map(measure, batch))
    numbers = [
        sum(pages[str(p)]["rows"] for p in group) for group in (PAGES[:11], PAGES[11:])
    ]
    if numbers != [300, 104]:
        raise ValueError(f"Unexpected row counts {numbers}. Verify OpenCV and mapping.")
    return pages


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("pages", type=Path)
    ap.add_argument(
        "--check-lines",
        type=Path,
        help="directory with original pipeline line box files",
    )
    ap.add_argument("--jobs", type=int, default=1)
    a = ap.parse_args()
    print(json.dumps(results(a.pages, a.jobs, a.check_lines), indent=2))
