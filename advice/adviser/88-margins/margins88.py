"""Extend top and bottom in rectified coordinates and build unranked contact sheets."""

import argparse
import csv
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src"))
from ink import darkness, ink_mask  # noqa: E402
from pages import load_rgb, warp  # noqa: E402

cv2.setNumThreads(1)
RESERVED = {25, 45, 64, 85, 91, 113}
EDGES = ("top", "bottom")
PAD = 130
OLD = 190


def inventory():
    pages = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    records = {r["page"]: r for r in pages if r["page"] not in RESERVED}
    if set(records) != set(range(1, 126)) - RESERVED:
        raise ValueError("wrong development inventory")
    return records


def ids():
    keys = [(p, e) for p in sorted(inventory()) for e in EDGES]
    random.Random(88).shuffle(keys)
    return {key: i for i, key in enumerate(keys, 1)}


def camera(rec):
    if rec["page"] in RESERVED:
        raise ValueError("reserved page")
    src = load_rgb(ROOT / "photos/PB-Lect29-30" / rec["photo"])
    if rec["rotate180"]:
        src = np.ascontiguousarray(src[::-1, ::-1])
    quad = np.array(rec["quad"], np.float32)
    if rec["side"] == "M":
        spec = json.loads((ROOT / "annotations/reshoots.json").read_text())[
            rec["photo"]
        ]
        quad = np.array(spec["pages"][str(rec["page"])], np.float32) * (
            src.shape[1] / spec["preview_w"]
        )
    return src, quad


def extend(rec):
    src, quad = camera(rec)
    a, b = rec["crop_x"]
    w, h = rec["size"]
    old = warp(src, quad, h)
    sw = old.shape[1]
    dst = np.array([[0, 0], [sw - 1, 0], [sw - 1, h - 1], [0, h - 1]], np.float32)
    mat = cv2.getPerspectiveTransform(quad, dst)

    # Reuse the same projective map below. Translate a separate thin band above.
    def view(transform, rows):
        return cv2.warpPerspective(
            src,
            transform,
            (sw, rows),
            flags=cv2.INTER_CUBIC,
            borderMode=cv2.BORDER_REPLICATE,
        )[:, a:b]

    rgb = np.concatenate(
        (
            view(np.array([[1, 0, 0], [0, 1, PAD], [0, 0, 1]]) @ mat, PAD),
            view(mat, h + PAD),
        )
    )
    if rgb.shape != (2 * PAD + h, w, 3):
        raise ValueError("wrong shape")
    np.testing.assert_array_equal(rgb[PAD : PAD + h], old[:, a:b])
    # Only the extensions are new evidence. Exclude extrapolated cubic pixels.
    valid = np.ones((h + 2 * PAD, w), bool)
    for start in [-PAD, h]:
        yy, xx = np.mgrid[start : start + PAD, a:b]
        xy = cv2.perspectiveTransform(
            np.stack([xx, yy], axis=2).astype(np.float64), np.linalg.inv(mat)
        )
        ok = np.all((xy >= 1) & (xy < np.array(src.shape[1::-1]) - 2), axis=2)
        valid[start + PAD : start + 2 * PAD] = ok
    return rgb, valid


def components(mask, dark, valid):
    _, lab, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8))
    H, W = mask.shape
    results = {e: [] for e in EDGES}
    for k, (x, y, w, h, area) in enumerate(stats[1:], 1):
        if not (
            area >= 60
            and 6 <= w <= 300
            and 6 <= h <= 300
            and x > W * 0.05
            and x + w < 0.95 * W
            and 0 < y
            and y + h < H
        ):
            continue
        if y <= PAD - 5:
            edge, part = "top", slice(0, int(PAD - y))
        elif y + h >= H - PAD + 5:
            edge, part = "bottom", slice(max(0, int(H - PAD - y)), None)
        else:
            continue
        sub = np.s_[y : y + h, x : x + w]
        ink = lab[sub] == k
        outside = int(ink[part].sum())
        if outside < 40 or not valid[sub][ink].all() or dark[sub][ink].max() < 0.35:
            continue
        results[edge].append((outside, int(x), int(y) - PAD, int(w), int(h)))
    return results


def strip(rgb, valid, edge):
    view = slice(None, PAD + OLD) if edge == "top" else slice(-PAD - OLD, None)
    img = rgb[view].copy()
    img[~valid[view]] = 128
    return Image.fromarray(img)


def crossing_score(marks, edge, height):
    """Exploratory score. Require ink reaching 5 px into the old view."""
    return sum(
        outside
        for outside, x, y, w, h in marks
        if (y + h >= 5 if edge == "top" else y <= height - 5)
    )


def one(job):
    rec, rows, numbers, folder = job
    p = rec["page"]
    rgb, valid = extend(rec)
    dark = darkness(rgb)
    found = components(ink_mask(dark), dark, valid)
    metrics = []
    for e in EDGES:
        idx = numbers[p, e]
        top = e == "top"
        band = valid[:PAD] if top else valid[-PAD:]
        distance = min(
            (r[1] if top else rec["size"][1] - r[3] for r in rows),
            default=rec["size"][1],
        )
        marks = found[e]
        score = sum(r[0] for r in marks)
        biggest = ",".join(map(str, max(marks)[1:])) if marks else "-"
        metrics.append(
            (
                idx,
                p,
                e,
                int(distance),
                int(band.sum()),
                band.size,
                len(marks),
                score,
                biggest,
                crossing_score(marks, e, rec["size"][1]),
            )
        )
        if folder:
            strip(rgb, valid, e).save(folder / f"{idx:03}.png", compress_level=1)
    return metrics


def sheets(folder, numbers):
    order = sorted((i, e) for (_, e), i in numbers.items())
    for off in range(0, len(order), 20):
        result = Image.new("RGB", (1400, 1170), "white")
        d = ImageDraw.Draw(result)
        for j, (idx, edge) in enumerate(order[off : off + 20]):
            x = j % 2 * 700
            y = j // 2 * 117
            with Image.open(folder / f"{idx:03}.png") as im:
                result.paste(
                    im.resize((640, 104), Image.Resampling.LANCZOS), (x + 40, y + 4)
                )
            yy = y + 4 + round((PAD if edge == "top" else OLD) * 104 / (PAD + OLD))
            d.text((x, yy - 7), f"{idx:03}{edge[0]}", fill="black")
            for u, s in [(x + 39, -1), (x + 680, 1)]:
                d.polygon(
                    [(u, yy), (u + 9 * s, yy - 4), (u + 9 * s, yy + 4)], fill="red"
                )
        result.save(folder / f"sheet{1 + off // 20:02}.png")


def run(workers, folder, crossing=False):
    if folder:
        if folder.resolve().is_relative_to(ROOT):
            raise ValueError("use a new directory outside Git")
        folder.mkdir(mode=0o700, exist_ok=False)
    records = inventory()
    numbers = ids()
    boxes = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    jobs = [
        (rec, boxes[f"{p:03}"]["rows"], numbers, folder)
        for p, rec in sorted(records.items())
    ]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        metrics = [r for rows in pool.map(one, jobs) for r in rows]
    if folder:
        sheets(folder, numbers)
    wr = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    fields = "id page edge gap valid possible pieces pixels largest_xywh".split()
    wr.writerow(fields + ["crossing"] if crossing else fields)
    wr.writerows(metrics if crossing else (m[:-1] for m in metrics))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--strips", type=Path)
    ap.add_argument("--crossing", action="store_true", help="append exploratory score")
    opts = ap.parse_args()
    run(opts.workers, opts.strips, opts.crossing)
