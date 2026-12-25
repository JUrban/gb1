"""One reading unit per rectified page, without recognition or a reference."""

import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "18-ownership"))
from layout import geometry, read, valid  # isort: skip


def longest(a, minimum):
    """Longest ink path advancing one row per step, with sideways movement <= 1."""
    n, m = a.shape
    if n < minimum:
        return
    d = np.zeros((n + 1, m + 2), dtype=np.int32)
    for i in range(n):
        prev = d[i]
        d[i + 1, 1:-1] = a[i] * (
            1 + np.maximum(np.maximum(prev[:-2], prev[2:]), prev[1:-1])
        )
    end, x = map(int, np.unravel_index(d.argmax(), d.shape))
    size = int(d[end, x])
    if size < minimum:
        return
    start = end - size
    lo = hi = x
    for i in range(end - 1, start, -1):
        need = i - start
        if d[i, x] != need:
            x = x - 1 if d[i, x - 1] == need else x + 1
        assert d[i, x] == need
        lo = min(lo, x)
        hi = max(hi, x)
    return [lo - 1, start, hi, end]


def strokes(mask, s):
    radius = max(1, round(0.03 * s))
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * radius + 1,) * 2)
    joined = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_CLOSE, kernel)
    _, lab, stats, _ = cv2.connectedComponentsWithStats(joined, connectivity=8)
    width = mask.shape[1]
    for i in np.flatnonzero(stats[:, 2:4].max(axis=1) >= 6 * s):
        if not i:
            continue
        x, y, w, h = map(int, stats[i, :4])
        same = lab[y : y + h, x : x + w] == i
        for axis, pic in [("h", same.T), ("v", same)]:
            v = longest(pic, 6 * s)
            if v is None:
                continue
            u, t, r, b = v
            if axis == "v" and not 0.03 * width < x + (u + r) / 2 < 0.97 * width:
                continue
            box = (
                [x + u, y + t, x + r, y + b]
                if axis == "v"
                else [x + t, y + u, x + b, y + r]
            )
            yield {"kind": axis, "box": box, "weight": (b - t) ** 2}


def window(cues, h):
    """Max weight of complete cues. Center on the winning group, clamped to edges."""
    k = h // 4
    if not k:
        raise ValueError("page too short")
    weight = np.zeros(h - k + 1, np.int64)
    for c in cues:
        _, top, _, bot = c["box"]
        a = max(0, bot - k)
        b = min(top, h - k)
        if a <= b:
            weight[a : b + 1] += c["weight"]
    candidate = int(weight.argmax())
    if not weight[candidate]:
        return
    members = [
        i
        for i, c in enumerate(cues)
        if candidate <= c["box"][1] and c["box"][3] <= candidate + k
    ]
    top = min(cues[i]["box"][1] for i in members)
    bot = max(cues[i]["box"][3] for i in members)
    start = min(h - k, max(0, (top + bot - k) // 2))
    assert start <= top and bot <= start + k
    return {
        "span": [start, start + k],
        "weight": int(weight[candidate]),
        "members": members,
    }


def joint(traces, pairs, s):
    for i, c in enumerate(traces):
        x, y, u, v = c["box"]
        for j, d in enumerate(pairs):
            a, b, r, t = d["box"]
            if max(x, a) - min(u, r) <= s and max(y, b) - min(v, t) <= s:
                yield {
                    "kind": "joint",
                    "box": [min(x, a), min(y, b), max(u, r), max(v, t)],
                    "weight": 1,
                    "stroke": i,
                    "pair": j,
                }


def inspect(path, check=None):
    rgb, seg, rows = read(path)
    if check and not valid(rows, json.loads(check.read_text())):
        raise ValueError("row rectangles disagree")
    s = float(seg["scale"])
    geom = geometry(rows, seg["stats"], s, rgb.shape[1::-1])
    traces = list(strokes(seg["mask"], s))
    pairs = [
        {"kind": "pair", "box": p["box"], "weight": p["area"], "rows": p["rows"]}
        for p in geom["pairs"]
    ]
    h, w = rgb.shape[:2]
    result = {"scale": s, "size": [w, h], "rows": len(rows)}
    for method, signals in [
        ("stroke", traces),
        ("shared", pairs),
        ("joint", list(joint(traces, pairs, s))),
    ]:
        result[method] = {
            "cues": signals,
            "pick": window(signals, h),
            "oversize": [
                i for i, c in enumerate(signals) if c["box"][3] - c["box"][1] > h // 4
            ],
        }
    return rgb, result


PROMPT = """Read the region as one piece before choosing a line order.
First, locate surviving writing, cancellations, alternatives above or below a line,
frames, side notes and any arrows or insertion points. Record when something
continues beyond the crop. A normal region with no corrections is possible.
Second, give each piece its own reading and confidence, including cancelled drafts.
State which piece replaces which, and where any insertion belongs. Do not mix
cancelled and surviving text. Keep unresolved signs open. Use the original page
to check attachments and mark coordinates relative to the whole page.
"""


def packet(path, dest, method="stroke", check=None):
    rgb, result = inspect(path, check)
    pick = result[method]["pick"]
    dest.mkdir(parents=True, exist_ok=False)
    (dest / "selection.json").write_text(json.dumps(result, indent=2) + "\n")
    if pick:
        folder = dest / "reader"
        folder.mkdir()
        top, bot = pick["span"]
        Image.fromarray(rgb[top:bot]).save(folder / "region.png")
        (folder / "instructions.txt").write_text(
            PROMPT + f"\nOn the full page y in [{top}, {bot}), starting at zero.\n"
        )
    return pick


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("page", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--method", choices=["stroke", "shared", "joint"], default="stroke")
    ap.add_argument("--check-lines", type=Path)
    a = ap.parse_args()
    print(packet(a.page, a.out, a.method, a.check_lines))
