"""Make private, complete row strips with no pointers and a separate word gallery."""

import argparse
import csv
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

from panel61 import HERE, archive, panel, private

sys.path.insert(0, str(HERE.parent / "14-reread"))
from cases55 import EXCLUDE, ROOT
from geometry import from_original
from segment import segment_page


def examples(words):
    spec = json.loads((ROOT / "config/folds.json").read_text())
    pages = {
        p for block in spec["folds"] if block["fold"] in (3, 4) for p in block["pages"]
    } - EXCLUDE
    seen = defaultdict(set)
    with (ROOT / "transcription/occurrences.tsv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            p = int(row["page"])
            if p not in pages or row["alignment"] != "hand":
                continue
            w = row["norm"]
            if w in words and p not in seen[w] and len(seen[w]) < 2:
                x, _, u, _ = map(int, row["bbox"].split(","))
                seen[w].add(p)
                yield p, int(row["line"]), (w, len(seen[w])), (x, u)


def page(job):
    rec, pin, items = job
    if rec["page"] in EXCLUDE:
        raise ValueError("excluded page")
    cv2.setNumThreads(1)
    seg = segment_page(from_original(rec))
    out = {}
    for r, key, interval in items:
        line = seg["lines"][r]
        assert pin[r] == [line.x0, line.y0, line.x1, line.y1]
        a, b = interval if interval else (line.x0, line.x1)
        mask = np.isin(seg["lab"][line.y0 : line.y1, a:b], line.cc)
        y, x = np.nonzero(mask)
        if len(x) == 0:
            raise ValueError("empty ink")
        view = mask[y.min() : y.max() + 1, x.min() : x.max() + 1]
        out[key] = Image.fromarray((~view).astype("uint8") * 255)
    return out


def collect(cards, jobs):
    pin = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    records = {
        r["page"]: r
        for r in json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    }
    bypage = defaultdict(list)
    words = sorted({w for c in cards for w in c.pair})
    for i, c in enumerate(cards, 1):
        fold, p, r = c.site.row
        assert fold < 3 and p not in EXCLUDE and (p, r) != (22, 20)
        bypage[p].append((r, i, None))
    target = set(bypage)
    for p, r, key, box in examples(words):
        assert p not in target
        bypage[p].append((r, key, box))
    tasks = [
        (records[p], pin[f"{p:03d}"]["rows"], items) for p, items in bypage.items()
    ]
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        result = {k: im for block in pool.map(page, tasks) for k, im in block.items()}
    assert len(result) == sum(map(len, bypage.values()))
    return words, result


def paste(sheet, im, x, y, width, height):
    r = min(width / im.width, height / im.height)
    scaled = im.resize(
        (max(1, round(r * im.width)), max(1, round(r * im.height))),
        Image.Resampling.LANCZOS,
    )
    sheet.paste(scaled, (x, y + (height - scaled.height) // 2))


def render(out, jobs):
    private(out).mkdir(mode=0o700)
    rows, _ = archive()
    cards = panel(rows)
    words, views = collect(cards, jobs)
    sheet = Image.new("L", (1180, 105 * ((len(words) + 1) // 2)), 255)
    draw = ImageDraw.Draw(sheet)
    for j, w in enumerate(words):
        x, y = (j % 2) * 590, (j // 2) * 105
        draw.text(
            (x + 6, y + 37),
            w.replace("ä", "ae").replace("ö", "oe"),
            fill=0,
            font_size=19,
        )
        for i in (1, 2):
            if (w, i) in views:
                paste(sheet, views[w, i], x + 110 + 232 * (i - 1), y + 6, 210, 90)
    sheet.save(out / "examples.png")
    for start in range(0, len(cards), 10):
        sheet = Image.new("L", (1450, 1080), 255)
        draw = ImageDraw.Draw(sheet)
        for i in range(start + 1, min(start + 11, len(cards) + 1)):
            y = (i - start - 1) * 108
            draw.text((3, y + 34), f"{i:02}", fill=0, font_size=21)
            paste(sheet, views[i], 50, y + 4, 1395, 98)
        sheet.save(out / f"rows_{start // 10}.png")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    ap.add_argument("--jobs", type=int, default=1)
    opts = ap.parse_args()
    render(opts.out, opts.jobs)
