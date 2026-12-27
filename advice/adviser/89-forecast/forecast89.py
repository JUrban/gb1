"""Predict held-out ink by aligning other pages only to the visible part."""

import argparse
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path

import cv2
import numpy as np

from samples89 import OPTIONS

PAD = 8
LEFT = 16
WIDTH = 64
CANVAS = 2 * LEFT + WIDTH
NEW = 32
SHIFT = 4
SIZES = (56, 64, 72)


@dataclass(frozen=True)
class Fit:
    cosine: float
    width: int
    dx: int
    dy: int


def read(path):
    with np.load(path, allow_pickle=False) as f:
        meta = json.loads(str(f["metadata"]))
        tiles = {
            k: (f[k] > 0).astype(np.float32) for k, v in meta.items() if v[2] == "ok"
        }
        return (
            meta,
            tiles,
            (f["top"] > 0).astype(np.float32),
            (f["below"] > 0).astype(np.float32),
        )


def blurred(arr):
    # Always called separately above and below the cut.
    return cv2.GaussianBlur(arr, (7, 7), 1.25, borderType=cv2.BORDER_CONSTANT)


def resize(a, w, h):
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)


def query_view(top):
    ys, xs = np.nonzero(top)
    x, y = int(xs.min()), int(ys.min())
    width = int(xs.max()) + 1 - x
    h = max(1, round((len(top) - y) * WIDTH / width))
    out = np.zeros((h + PAD, CANVAS), np.float32)
    out[PAD:, LEFT : LEFT + WIDTH] = resize(top[y:, x : x + width], WIDTH, h)
    return blurred(out), (x, width)


def reveal(below, position):
    x, w = position
    scale = WIDTH / w
    start = LEFT - round(x * scale)
    size = max(1, round(below.shape[1] * scale))
    h = max(1, round(len(below) * scale))
    sub = resize(below, size, h)
    out = np.zeros((NEW, CANVAS), np.float32)
    lo, hi = max(0, start), min(CANVAS, start + size)
    out[: min(h, NEW), lo:hi] = sub[:NEW, lo - start : hi - start]
    return blurred(out)


def templates(tile):
    h, w = tile.shape
    return {size: resize(tile, size, max(1, round(h * size / w))) for size in SIZES}


def place(ref, height, dx, dy, extra=0):
    h, w = ref.shape
    x = LEFT + (WIDTH - w) // 2 + dx + extra
    y = PAD + dy
    out = np.zeros((height, CANVAS + 2 * extra), np.float32)
    if y < height:
        out[y : y + h, x : x + w] = ref[: height - y]
    return out


def fit(observed, bank):
    # 9 horizontal offsets per correlation call. Padding ensures the
    # entire template remains in view for every offset.
    best = None
    for size, ref in bank.items():
        for dy in range(-SHIFT, SHIFT + 1):
            raster = blurred(place(ref, len(observed), 0, dy, SHIFT))
            norm = float(np.sqrt(np.sum(raster * raster) * np.sum(observed * observed)))
            scores = cv2.matchTemplate(raster, observed, cv2.TM_CCORR)[0]
            j = int(scores.argmax())
            value = float(scores[j]) / norm if norm > 0 else 0.0
            if best is None or value > best.cosine:
                best = Fit(value, size, SHIFT - j, dy)
    return best


def predict(height, bank, chosen):
    out = place(bank[chosen.width], height + NEW, chosen.dx, chosen.dy)
    return blurred(out[:height]), blurred(out[height:])


def cosine(a, b):
    norm = np.sqrt(np.sum(a * a) * np.sum(b * b))
    return float(np.sum(a * b) / norm) if norm else 0.0


def score(view, truth, bank, chosen):
    old, new = predict(len(view), bank, chosen)
    visible = cosine(view, old)
    if abs(visible - chosen.cosine) > 1e-5:
        raise ArithmeticError("registration changed")
    complete = cosine(np.vstack((view, truth)), np.vstack((old, new)))
    return dict(
        **asdict(chosen), sse=float(np.sum((new - truth) ** 2)), complete=complete
    )


def ending(word):
    return "ung" if word.endswith("ung") else "n"


def pools(labels, key):
    same = []
    other = []
    word = labels[key]
    if word in OPTIONS:
        raise ValueError("target option in controls")
    for k, w in labels.items():
        if k[:3] == key[:3] or w in OPTIONS:
            continue
        if w == word:
            same.append(k)
        elif ending(w) != ending(word):
            other.append(k)
    return same, other


def winner(view, keys, banks):
    return max(
        ((k, fit(view, banks[k])) for k in sorted(keys)),
        key=lambda item: item[1].cosine,
    )


def controls(job):
    path, keys = job
    meta, tiles, _, _ = read(path)
    labels = {k: meta[k][0] for k in tiles}
    banks = {k: templates(t) for k, t in tiles.items() if labels[k] not in OPTIONS}
    results = []
    for key in keys:
        same, other = pools(labels, key)
        word = labels[key]
        record = dict(id=key, word=word, ending=ending(word), n=[len(same), len(other)])
        if same and other:
            tile = tiles[key]
            cut = round(len(tile) * 0.75)
            view, pos = query_view(tile[:cut])
            chosen = [winner(view, g, banks) for g in (same, other)]
            truth = reveal(tile[cut:], pos)
            for side, (k, reg) in zip(("same", "other"), chosen, strict=True):
                record[side] = dict(
                    id=k, word=labels[k], **score(view, truth, banks[k], reg)
                )
        results.append(record)
    return results


def target(meta, tiles, top, below, trim):
    if trim:
        top, below = top.copy(), below.copy()
        x, w = query_view(top)[1]
        top[:, : x + round(w / 5)] = 0
        below[:, : x + round(w / 5)] = 0
    view, pos = query_view(top)
    banks = {k: templates(t) for k, t in tiles.items() if meta[k][0] in OPTIONS}
    chosen = {k: fit(view, b) for k, b in banks.items()}
    truth = reveal(below, pos)
    return [
        dict(id=k, word=meta[k][0], box=meta[k][1], **score(view, truth, banks[k], reg))
        for k, reg in chosen.items()
    ]


def clean(obj):
    if isinstance(obj, dict):
        return {k: clean(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return list(map(clean, obj))
    return round(obj, 6) if isinstance(obj, float) else obj


def run(path, workers):
    meta, tiles, top, below = read(path)
    keys = sorted(k for k in tiles if meta[k][0] not in OPTIONS)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(
            pool.map(controls, [(path, keys[i::workers]) for i in range(workers)])
        )
    return clean(
        dict(
            status=dict(Counter(v[2] for v in meta.values())),
            controls=sorted(sum(parts, []), key=lambda r: r["id"]),
            full=target(meta, tiles, top, below, False),
            trim=target(meta, tiles, top, below, True),
        )
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("private_npz", type=Path)
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()
    print(
        json.dumps(
            run(args.private_npz, args.workers), ensure_ascii=False, sort_keys=True
        )
    )
