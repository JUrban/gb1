"""Private shuffled outline sheet and common extraction from development images."""

import argparse
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageOps

KITS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(KITS / d) for d in ("14-reread", "59-argument")]
from geometry import ROOT, from_original
from segment import segment_page
from stroke59 import CHECKS, LOOPS, protrusion

PAIR = ("zu", "zunächst")
EXPECTED = {"zu": 29, "zunächst": 6, "zb": 7, "zur": 10, "zum": 5, "zwei": 10}


def select():
    reserved = set(
        json.loads((ROOT / "config/folds.json").read_text())["test_pages_excluded"]
    )
    assert reserved == {25, 45, 64, 85, 91, 113}
    entries = defaultdict(list)
    counts = Counter()
    seen = set()
    with (ROOT / "transcription/occurrences.tsv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            p = int(r["page"])
            if p in reserved or r["alignment"] != "hand":
                continue
            key = (p, int(r["line"]), int(r["word"]))
            if key == (22, 20, 10) or r["norm"] not in EXPECTED:
                continue
            if key in seen:
                raise ValueError("Duplicate occurrence")
            seen.add(key)
            x, _, u, _ = map(int, r["bbox"].split(","))
            entries[p].append((key, r["norm"], x, u))
            counts[r["norm"]] += 1
    if counts != EXPECTED:
        raise ValueError("Changed cohort")
    return entries


def contrast(a):
    f = a.astype(np.float32)
    return cv2.GaussianBlur(f, (0, 0), 12) - f


def sources():
    with Image.open(ROOT / "photos/PB-Vorl1927/IMG_1094.jpeg") as im:
        ink = contrast(np.asarray(ImageOps.exif_transpose(im).convert("L")))
    for name in LOOPS:
        p, (x, y, u, v) = CHECKS[name]
        assert p in (8, 9)
        yield PAIR[int(not name.startswith("zu"))], ink[y:v, x:u]


def both():
    manifest = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    rows = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    entries = select()
    out = {}
    for rec in manifest:
        p = rec["page"]
        if p not in entries:
            continue
        rgb = from_original(rec)
        seg = segment_page(rgb)
        ink = contrast(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY))
        for key, name, x, u in entries.pop(p):
            i = key[1]
            line = seg["lines"][i]
            assert [line.x0, line.y0, line.x1, line.y1] == rows[f"{p:03d}"]["rows"][i]
            area = np.s_[max(0, line.y0 - 2) : line.y1 + 2, x:u]
            keep = np.isin(seg["lab"][area], line.cc)
            near = cv2.dilate(keep.astype("uint8"), np.ones((5, 5), "uint8"))
            out[key] = (p, name, ink[area] * near, keep.astype("uint8") * 255)
    assert not entries
    cuttings = [out[key] for key in sorted(out)]
    random.Random(6035).shuffle(cuttings)
    return [row[:3] for row in cuttings], [(p, w, b) for p, w, _, b in cuttings]


def main_sign(ink, threshold):
    mask = ink > threshold
    try:
        right, left = protrusion(mask)
    except ValueError:
        return None
    _, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8))
    i = 1 + np.argmax(stats[1:, 4])
    x, y, w, h, _ = stats[i]
    return (labels[y : y + h, x : x + w] == i), right, left


def render(dest, items):
    if dest.resolve().is_relative_to(ROOT):
        raise ValueError("Choose a private path outside the repository")
    sheet = Image.new("L", (8 * 145, 10 * 145), 255)
    draw = ImageDraw.Draw(sheet)

    def put(i, ink, title):
        x = (i % 8) * 145
        y = (i // 8) * 145
        draw.text((x + 4, y + 2), title, fill=0, font_size=16)
        item = main_sign(ink, 50)
        if item is None:
            return
        mask = item[0]
        im = Image.fromarray((~mask).astype("uint8") * 255)
        im = ImageOps.contain(im, (125, 113), Image.Resampling.BILINEAR)
        sheet.paste(im, (x + (145 - im.width) // 2, y + 21 + (114 - im.height) // 2))

    for j, (name, ink) in enumerate(sources()):
        put(j, ink, name.replace("ä", "ae"))
    for j, (_, _, ink) in enumerate(items, 1):
        put(7 + j, ink, f"{j:02}")
    sheet.save(dest)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("private_sheet", type=Path)
    cv2.setNumThreads(1)
    ap.add_argument("--components", action="store_true")
    opts = ap.parse_args()
    render(opts.private_sheet, both()[int(opts.components)])
