"""Private comparisons for the Bernays editors. Only local output and no answer labels on sheets."""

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
sys.path.insert(0, str(HERE.parent / "14-reread"))
from geometry import ROOT, from_original
from segment import segment_page

GROUPS = {
    "H": [
        (22, 16, 0),
        (22, 20, 10),
        (5, 17, 1),
        (57, 12, 0),
        (87, 27, 1),
        (48, 1, 2),
        (56, 8, 1),
        (75, 3, 3),
        (120, 2, 2),
        (38, 17, 0),
        (41, 3, 5),
        (31, 16, 0),
        (3, 6, 4),
        (22, 19, 4),
        (5, 17, 6),
        (67, 14, 1),
        (63, 10, 0),
        (31, 18, 3),
        (37, 16, 11),
        (39, 11, 4),
    ],
    "D": [
        (8, 25, 3),
        (8, 26, 3),
        (42, 4, 6),
        (42, 8, 9),
        (7, 8, 12),
        (8, 20, 3),
        (9, 15, 1),
        (10, 10, 5),
        (10, 14, 3),
        (11, 2, 4),
        (14, 18, 2),
        (15, 11, 3),
        (97, 7, 5),
        (7, 8, 10),
        (8, 26, 5),
        (10, 10, 3),
        (10, 14, 5),
        (30, 8, 9),
        (8, 4, 9),
        (8, 19, 8),
    ],
}


def split(page, groups):
    return [k for g in groups.values() for k in g if k[0] == page]


def index(groups=GROUPS):
    data = {}
    with (ROOT / "transcription/occurrences.tsv").open(encoding="utf-8") as file:
        for r in csv.DictReader(file, delimiter="\t"):
            key = tuple(int(r[x]) for x in ("page", "line", "word"))
            if key in split(key[0], groups):
                if key in data or r["alignment"] != "hand":
                    raise ValueError(key)
                data[key] = r
    return data


def prepare(opts, *, allow_empty=False):
    rec, pin, items = opts
    cv2.setNumThreads(1)
    rgb = from_original(rec)
    seg = segment_page(rgb)
    lines = seg["lines"]
    if any([l.x0, l.y0, l.x1, l.y1] != b for l, b in zip(lines, pin, strict=True)):
        raise ValueError(
            f"line segmentation disagrees with annotations at {rec['page']}"
        )
    out = []
    for key, box in items:
        _, i, _ = key
        x0, _y0, x1, _y1 = map(int, box.split(","))
        l = lines[i]
        # Boundaries supplied by the existing CTC index. Suppress other rows.
        sl = np.s_[max(0, l.y0 - 2) : l.y1 + 2, x0:x1]
        keep = np.isin(seg["lab"][sl], l.cc)
        y, x = np.nonzero(keep)
        if not len(y):
            if allow_empty:
                continue
            raise ValueError(key)
        crop = keep[y.min() : 1 + y.max(), x.min() : 1 + x.max()]
        out.append((key, crop, float(seg["scale"])))
    return out


def render(opts, groups=GROUPS):
    d = opts.out
    d.mkdir(exist_ok=True, parents=True)
    public = d / "reader"
    public.mkdir(exist_ok=False)
    data = index(groups)
    reserved = set(
        json.loads((ROOT / "config/folds.json").read_text())["test_pages_excluded"]
    )
    manifest = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    pin = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    pages = {k[0] for g in groups.values() for k in g}
    if pages.intersection(reserved):
        raise ValueError("reserved pages")
    jobs = [
        (
            r,
            pin[f"{r['page']:03d}"]["rows"],
            [(k, data[k]["bbox"]) for k in split(r["page"], groups)],
        )
        for r in manifest
        if r["page"] in pages
    ]
    with ProcessPoolExecutor(max_workers=opts.jobs) as pool:
        crops = {
            key: (mask, scale)
            for out in pool.map(prepare, jobs)
            for key, mask, scale in out
        }
    keymap = {}
    masks = {}
    rng = random.Random(opts.seed)
    for group, ids in groups.items():
        order = rng.sample(ids, len(ids))
        sheet = Image.new("L", (1200, 750), 255)
        draw = ImageDraw.Draw(sheet)
        for i, k in enumerate(order):
            name = f"{group}{i + 1:02d}"
            mask, scale = crops[k]
            masks[name] = mask
            keymap[name] = {"id": k, "index": data[k]["norm"], "scale": scale}
            h, w = mask.shape
            factor = min(268 / w, 120 / h, 1.5)
            patch = Image.fromarray(np.where(mask, 0, 255).astype("uint8")).resize(
                (round(factor * w), round(factor * h)), Image.Resampling.LANCZOS
            )
            cy, cx = divmod(i, 4)
            x, y = cx * 300, cy * 150
            draw.text((x + 5, y + 4), name, fill=0, font_size=16)
            sheet.paste(patch, (x + 150 - patch.width // 2, y + 84 - patch.height // 2))
        sheet.save(public / (group + ".png"))
    (d / "key.json").write_text(json.dumps(keymap, indent=2))
    np.savez_compressed(d / "masks.npz", **masks)
    print(len(jobs), "pages match the pinned boxes;", len(keymap), "outlines")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--jobs", type=int, default=1)
    render(ap.parse_args())
