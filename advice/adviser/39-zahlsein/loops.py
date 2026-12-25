"""Measure the last turn of selected small signs in Bernays's hand."""

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy.ndimage import binary_fill_holes

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "32-avoidance"))
from inventory import from_original, manifest, segment_page
from search import ROOT, load

TARGET = (117, 11, 154)
QUANTIFIER = [
    (60, 22, 234),
    (69, 18, 289),
    (74, 3, 10),
    (74, 4, 20),
    (75, 25, 447),
    (76, 17, 200),
    (76, 23, 254),
    (95, 5, 32),
    (97, 11, 163),
    (114, 11, 150),
    (115, 5, 74),
    (115, 7, 122),
    (115, 8, 135),
]
PLAIN = [
    (117, 14, 206),
    (108, 13, 148),
    (44, 29, 156),
    (44, 29, 154),
    (44, 31, 170),
    (44, 31, 179),
    (44, 32, 193),
    (18, 3, 43),
    (31, 14, 121),
]
ALL = [TARGET] + QUANTIFIER + PLAIN
NUMBER = [(117, 11, 156), (117, 12, 170), (117, 14, 204)]
CONTEXT = [(57, 10, 145)]


def measure(mask):
    if mask.ndim != 2 or mask.shape[1] < 10 or not np.all(mask.any(0)):
        raise ValueError("use a complete connected component")
    t = mask.sum(0)
    x = (np.arange(mask.shape[1]) + 0.5) / mask.shape[1]
    central = t[(x >= 0.30) & (x < 0.70)].mean()
    end = t[x >= 0.76].mean()
    holes = binary_fill_holes(mask) & ~mask
    return {
        "body": round(float(central), 3),
        "end": round(float(end), 3),
        "ratio": round(float(end / central), 4),
        "hole_area": int(holes[:, x >= 0.5].sum()),
    }


def extract(job):
    rec, boxes, folder, measure_all = job
    cv2.setNumThreads(1)
    rgb = from_original(rec)
    if folder:
        # Keep the original ink, including the neighbours, for readers.
        Image.fromarray(rgb).save(folder / f"{rec['page']}.png", compress_level=1)
    seg = segment_page(rgb)
    out = {}
    for address, bounds in boxes.items():
        p, r, c = address
        x, y, w, h, area = map(int, seg["stats"][c])
        if (
            p != rec["page"]
            or c not in seg["lines"][r].cc
            or bounds != [x, y, x + w, y + h]
        ):
            raise ValueError(f"moved sign {address}")
        if address in ALL or measure_all:
            mask = seg["lab"][y : y + h, x : x + w] == c
            if mask.sum() != area:
                raise ValueError("partial sign")
            out[address] = measure(mask)
    return out


def mapping(k):
    where = {(int(z[0]), int(z[1]), int(z[3])): i for i, z in enumerate(k) if z[2] == 1}
    if len(where) != (k[:, 2] == 1).sum():
        raise ValueError("ambiguous component ID")
    return where


def results(k, x, vals):
    where = mapping(k)

    def sim(u, v):
        return round(float(x[where[u]] @ x[where[v]]), 6)

    idx = np.flatnonzero((k[:, 0] != TARGET[0]) & (k[:, 2] == 1))
    score = x @ x[where[TARGET]]
    order = idx[np.argsort(-score[idx], kind="stable")]
    rank = {i: j for j, i in enumerate(order, 1)}

    def record(a):
        return {
            "address": list(a),
            **vals[a],
            "cosine": sim(TARGET, a),
            "other_page_rank": rank.get(where[a]),
        }

    return {
        "target": record(TARGET),
        "quantifier": [record(a) for a in QUANTIFIER],
        "plain": [record(a) for a in PLAIN],
        "higher_than_plain": sum(
            vals[a]["ratio"] > vals[b]["ratio"] for a in QUANTIFIER for b in PLAIN
        ),
        "comparisons": len(QUANTIFIER) * len(PLAIN),
        "zahl_cosines": [
            [list(a), list(b), sim(a, b)]
            for i, a in enumerate(NUMBER)
            for b in NUMBER[i + 1 :]
        ],
        "begriffs_cosine": sim(TARGET, CONTEXT[0]),
        "other_page_candidates": len(order),
        "top20": [
            k[i, [0, 1, 3]].tolist() + [round(float(score[i]), 6)] for i in order[:20]
        ],
        "quantifier_list_in_top20": sum(
            rank.get(where[a], 21) <= 20 for a in QUANTIFIER
        ),
    }


def run(path, folder, jobs):
    with np.load(path) as a:
        k = a["keys"]
    where = mapping(k)
    if folder:
        if folder.resolve().is_relative_to(ROOT):
            raise ValueError("use a private directory")
        folder.mkdir(parents=True, mode=0o700, exist_ok=False)
    addrs = ALL + NUMBER + CONTEXT
    photos = {rec["page"]: rec for rec in manifest()}
    tasks = [
        (
            photos[p],
            {a: k[where[a], 4:].tolist() for a in addrs if a[0] == p},
            folder,
            False,
        )
        for p in sorted({a[0] for a in addrs})
    ]
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        vals = {key: v for d in pool.map(extract, tasks) for key, v in d.items()}
    keys, x = load(path)
    return results(keys, x, vals)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("inventory", type=Path)
    p.add_argument("--private", type=Path)
    p.add_argument("--jobs", type=int, default=3)
    opt = p.parse_args()
    print(json.dumps(run(opt.inventory, opt.private, opt.jobs), indent=2))
