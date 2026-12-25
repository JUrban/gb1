"""Look for near-collinear groups of possible list numbers on one deskewed sheet."""

import argparse
import itertools
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
from ink import darkness, ink_mask
from segment import clean_mask, components, text_scale


def read(path):
    cv2.setNumThreads(1)
    rgb = np.asarray(Image.open(path).convert("RGB"))
    return prepare(rgb)


def prepare(rgb):
    mask = clean_mask(ink_mask(darkness(rgb)))
    lab, stats, _, keep = components(mask)
    return {
        "rgb": rgb,
        "mask": mask,
        "lab": lab,
        "stats": stats,
        "scale": float(text_scale(stats, keep)),
    }


def candidates(page):
    s = float(page["scale"])
    mask, stats = page["mask"], page["stats"]
    eligible = []
    dot = []
    gap = []
    dots = [
        (x + w / 2, y + h / 2)
        for x, y, w, h, n in stats[1:].tolist()
        if 0.06 * s <= w <= 0.40 * s and 0.08 * s <= h <= 0.44 * s and n >= 0.28 * w * h
    ]
    for i, (x, y, w, h, n) in enumerate(stats.tolist()):
        if not (
            0.25 * s <= w <= 1.55 * s
            and 0.52 * s <= h <= 1.65 * s
            and 0.05 * w * h < n < 0.72 * w * h
        ):
            continue
        eligible.append(i)
        if any(
            -0.16 * s <= a - x - w <= 0.68 * s and abs(b - y - h) <= 0.35 * s
            for a, b in dots
        ):
            dot.append(i)
        blank = mask[y : y + h, max(0, x - round(2 * s)) : x]
        if np.count_nonzero(blank) <= 0.04 * h * 2 * s:
            gap.append(i)
    return {"eligible": eligible, "dot": dot, "gap": gap}


def runs(stats, s, ids):
    """Enumerate sloped lines from candidate pairs, allowing unequal steps."""
    s = float(s)
    xy = {
        i: (x + w / 2, y + h / 2) for i in ids for x, y, w, h in [stats[i, :4].tolist()]
    }
    remaining = sorted(ids, key=lambda i: (xy[i][1], i))
    while len(remaining) >= 4:
        found = set()
        for i, j in itertools.combinations(remaining, 2):
            x, y = xy[i]
            u, v = xy[j]
            if v - y < 2.5 * s:
                continue
            slope = (u - x) / (v - y)
            if not -0.55 <= slope <= 0.18:
                continue
            chain = []
            for k in remaining:
                a, b = xy[k]
                if abs(a - x - slope * (b - y)) > 0.52 * s:
                    continue
                if chain:
                    dy = b - xy[chain[-1]][1]
                    if dy < 0.97 * s:
                        continue
                    if dy > 6 * s:
                        if len(chain) >= 4:
                            found.add(tuple(chain))
                        chain = []
                chain.append(k)
            if len(chain) >= 4:
                found.add(tuple(chain))
        if not found:
            break

        def rank(group):
            x, y = map(np.asarray, zip(*(xy[i] for i in group)))
            a, b = np.polyfit(y, x, 1)
            return (-len(group), float(np.mean((x - y * a - b) ** 2)), group)

        winner = min(found, key=rank)
        yield list(winner)
        remaining = [i for i in remaining if i not in winner]


def detect(page):
    stats = page["stats"]
    sets = candidates(page)
    result = {"scale": float(page["scale"]), "raw_candidates": len(sets["eligible"])}
    for mode in ("gap", "dot"):
        groups = list(runs(stats, page["scale"], sets[mode]))
        result[mode] = {
            "candidates": len(sets[mode]),
            "groups": [
                {"ids": group, "boxes": stats[group, :4].tolist()} for group in groups
            ],
        }
    return result


def shape(page, i):
    x, y, w, h = page["stats"][i, :4]
    mask = page["lab"][y : y + h, x : x + w] == i
    v = cv2.resize(
        mask.astype("float32"), (28, 28), interpolation=cv2.INTER_AREA
    ).ravel()
    return v / np.linalg.norm(v)


def neighbours(page, gallery, queries):
    source = np.stack([shape(page, i) for i in gallery])
    q = np.stack([shape(page, i) for i in queries])
    sim = q @ source.T
    return (np.argmax(sim, axis=1) + 1).tolist(), [
        round(float(x), 3) for x in sim.max(axis=1)
    ]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("page", type=Path)
    print(json.dumps(detect(read(ap.parse_args().page)), indent=2))
