"""Silhouette stress test on 94.19-26. Rectify locally, no stored images."""

import json
import sys
from collections import Counter
from itertools import combinations, product
from math import comb

import cv2
import numpy as np

import predict118 as p

sys.path.insert(0, str(p.HERE.parent / "106-transfer"))
import pool106 as camera

LEAF = "IMG_1141_L"
D = 96
STEPS = list(product((-6, -3, 0, 3, 6), (-4, 0, 4)))


def sites():
    """Recover labels and align hand-marked windows with a separate pair of raw edits."""
    files = p.src.files27()[LEAF]
    first, second = map(p.src.edits, files)
    rows = []
    for row, word in sorted(first.keys() & second.keys()):
        if row < 19:
            continue
        a, b = first[row, word], second[row, word]
        if len(a) != 1 or len(b) != 1 or min(a[0][1], b[0][1]) < 60:
            continue
        seq, alt = [tuple(p.src.fnorm(s[0][0])) for s in (a, b)]
        if p.slots(seq) != p.slots(alt):
            raise ValueError("slot mismatch")
        for i, _ in p.slots(seq):
            if seq[i] in ("b", "c"):
                rows.append((row, seq[i] if seq[i] == alt[i] else "?"))
    areas = []
    lines = (p.HERE / "windows.txt").read_text().splitlines()
    for line, (row, label) in zip(lines, rows, strict=True):
        r, x, y, u, v = map(int, line.split())
        if row != r:
            raise ValueError("window mismatch")
        areas.append((row, label, (x, y, u, v)))
    if Counter(k for r, k in rows) != {"b": 8, "c": 17, "?": 1}:
        raise ValueError("inventory mismatch")
    return areas


def masks(gray, contrast):
    result = []
    for row, label, (x, y, u, v) in sites():
        crop = gray[y:v, x:u]
        shade = np.median(gray[max(0, y - 10) : v + 10, x - 10 : u + 10])
        ink = (crop < shade - contrast).astype(np.uint8)
        _, ids, stats, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
        # Some boxes also catch an edge of the preceding capital.
        keep = 1 + int(stats[1:, cv2.CC_STAT_AREA].argmax())
        if stats[keep, cv2.CC_STAT_AREA] < 200:
            raise ValueError("broken component")
        result.append((row, label, place(ids == keep)))
    return result


def place(ink):
    """Horizontal centre of box. Put the lowest ink pixel on a common line."""
    y, x = np.where(ink)
    out = np.zeros((D, D), dtype=bool)
    if not len(x) or x.max() - x.min() >= D - 14 or y.max() - y.min() >= D - 24:
        raise ValueError("empty or oversize")
    out[y - y.max() + D - 16, x - (x.min() + x.max()) // 2 + D // 2] = True
    return out


def bits(ink):
    return int.from_bytes(np.packbits(ink).tobytes(), "big")


def views(ink):
    return [bits(np.roll(ink, (dy, dx), axis=(0, 1))) for dx, dy in STEPS]


def fit(query, bank):
    """Best Dice overlap for each of b,c,bb,bc,cc. Both donors can move."""
    n = query.bit_count()
    scores = {k: [] for k in ("b", "c", "bb", "bc", "cc")}
    for j, (a, xs) in enumerate(bank):
        scores[a].append(
            max(2 * (x & query).bit_count() / (n + x.bit_count()) for x in xs)
        )
        for b, ys in bank[:j]:
            name = "".join(sorted((a, b)))
            best = 0.0
            for x in xs:
                for y in ys:
                    z = x | y
                    best = max(best, 2 * (z & query).bit_count() / (n + z.bit_count()))
            scores[name].append(best)
    return scores


def equal_chance(sets):
    """Exact P(max bc > max bb, max cc) for equal numbers of donor pairs.

    Independent uniform subsets within each family, sampled without replacement.
    Ties do not count as mixed wins. Donor pairs can share strokes.
    """
    bb, bc, cc = [sets[k] for k in ("bb", "bc", "cc")]
    n = min(map(len, (bb, bc, cc)))
    if not n:
        raise ValueError("empty family")
    wins = 0
    for i, score in enumerate(sorted(bc)):
        wins += (
            comb(i, n - 1)
            * comb(sum(s < score for s in bb), n)
            * comb(sum(s < score for s in cc), n)
        )
    return wins / (comb(len(bb), n) * comb(len(bc), n) * comb(len(cc), n))


def classify(scores):
    strongest = max(scores.values())
    names = [name for name, value in scores.items() if value == strongest]
    return names[0] if len(names) == 1 else "tie"


def controls(samples):
    """Every c and b. Also every within-row pair, overlaid without a shift."""
    bank = [(r, k, views(ink)) for r, k, ink in samples if k != "?"]
    queries = [(r, k, bits(ink)) for r, k, ink in samples]
    for (r, k, x), (s, h, y) in combinations(samples, 2):
        if r == s and "?" not in (k, h):
            queries.append((r, "".join(sorted((k, h))), bits(x | y)))
    for row, kind, query in queries:
        yield kind, fit(query, [(k, v) for r, k, v in bank if r != row])


def summarize(samples):
    measures = {}
    for name in ("b", "c", "?"):
        data = [ink for _, k, ink in samples if k == name]
        heights = [int(np.ptp(np.where(ink)[0])) + 1 for ink in data]
        areas = [int(ink.sum()) for ink in data]
        measures[name] = {
            "n": len(data),
            "height": [min(heights), max(heights)],
            "area": [min(areas), max(areas)],
        }
    matrix = {name: Counter() for name in ("b", "c", "bb", "bc", "cc", "?")}
    balanced = {k: [] for k in matrix}
    for kind, families in controls(samples):
        scores = {k: max(v) for k, v in families.items()}
        balanced[kind].append(equal_chance(families))
        matrix[kind][classify(scores)] += 1
        if kind == "?":
            measures["candidate_dice"] = {k: round(v, 4) for k, v in scores.items()}
    return {
        "measures": measures,
        "preferred": matrix,
        "mixed_win_equal_pairs": {
            kind: {
                "mean": round(sum(v) / len(v), 4),
                "minimum": round(min(v), 4),
                "maximum": round(max(v), 4),
            }
            for kind, v in balanced.items()
        },
    }


def photo():
    if p.src.excluded(LEAF):
        raise ValueError("reserved photo")
    cv2.setNumThreads(1)
    page = camera.camera(LEAF)
    if page.shape[:2] != (2800, 2214):
        raise ValueError("rectification changed")
    return cv2.cvtColor(page[1800:, 60:2060], cv2.COLOR_RGB2GRAY)


if __name__ == "__main__":
    gray = photo()
    print(
        json.dumps(
            {d: summarize(masks(gray, d)) for d in (35, 45, 55)},
            sort_keys=True,
            indent=2,
        )
    )
