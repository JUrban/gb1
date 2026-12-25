"""Post-score location checks. Keep all inspection sheets private."""

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from evaluate49 import options, ranking
from search49 import ROOT, archive

sys.path.insert(0, str(ROOT / "advice/adviser/14-reread"))


def inspect(data, refs, census):
    queue = ranking(data["records"], "text", "ink")
    with np.load(census) as f:
        components = {
            (p, r, c): b
            for p, r, t, c, *b in f["keys"].tolist()
            if t == 1 and (p, r) in refs
        }
    boxes = defaultdict(list)
    with (ROOT / "transcription/occurrences.tsv").open() as f:
        for word in csv.DictReader(f, delimiter="\t"):
            key = int(word["page"]), int(word["line"])
            if key in refs and word["alignment"] == "hand":
                x, _, u, _ = map(int, word["bbox"].split(","))
                boxes[key].append((int(word["word"]), word["norm"], x, u))
    leading = []
    hits = []
    rivals = []
    overlap = []
    for i, r in enumerate(queue, 1):
        key = tuple(r["key"])
        vote = r["ink"]["text"]
        cc, w = vote["component"], vote["word"]
        b = components[*key, cc]
        x, _, u, _ = b
        target = refs[key]
        if [t for _, t, _, _ in sorted(boxes[key]) if t] != target:
            valid = None
        else:
            valid = [
                j
                for j, t, lft, rgt in boxes[key]
                if lft <= (x + u) / 2 < rgt and t == w
            ]
        win = any(options(target, r["text"], w))
        row = {
            "rank": i,
            "key": list(key),
            "component": cc,
            "box": b,
            "win": win,
            "matching_indices": valid,
        }
        if i <= 20:
            leading.append(row)
            inside = [t for _, t, lft, rgt in boxes[key] if lft <= (x + u) / 2 < rgt]
            if {"für": "nicht", "nicht": "für"}.get(w) in inside:
                rivals.append(i)
                if len(inside) > 1:
                    overlap.append(i)
        if win:
            hits.append(row)
    return {
        "top20": leading,
        "wins": hits,
        "rival_ranks": rivals,
        "rival_overlaps": overlap,
        "narrow": sum(r["box"][2] - r["box"][0] < 30 for r in leading),
        "registered": sum(r["matching_indices"] is not None for r in leading),
    }


def sheets(results, dest):
    from geometry import from_original
    from PIL import Image, ImageDraw

    if dest.resolve().is_relative_to(ROOT):
        raise ValueError("private folder required")
    dest.mkdir(exist_ok=False, mode=0o700)
    pins = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    by_page = defaultdict(list)
    for r in results["top20"] + results["wins"]:
        by_page[r["key"][0]].append(r)
    if set(by_page) - {3, 8, 47, 51, 60, 84, 88, 89, 90, 92, 94, 103, 112, 114}:
        raise ValueError("unexpected page")
    grid = Image.new("RGB", (1120, 5 * 158), "white")
    for rec in json.loads((ROOT / "annotations/pages_manifest.json").read_text()):
        p = rec["page"]
        if p not in by_page:
            continue
        page = Image.fromarray(from_original(rec))
        for r in by_page[p]:
            x, y, u, v = r["box"]
            pos = r["rank"] - 1
            if pos < 20:
                a, b = (x + u) // 2, (y + v) // 2
                crop = page.crop((a - 136, b - 75, a + 136, b + 75)).convert("RGB")
                d = ImageDraw.Draw(crop)
                d.rectangle(
                    (136 + x - a, 75 + y - b, 135 + u - a, 74 + v - b), outline="red"
                )
                grid.paste(crop, (280 * (pos % 4), 158 * (pos // 4)))
            if r["win"]:
                i = r["key"][1]
                boxes = pins[f"{p:03d}"]["rows"][i - 1 : i + 2]
                left, top, right, bottom = zip(*boxes, strict=True)
                page.crop(
                    (
                        max(0, min(left) - 20),
                        max(0, min(top) - 10),
                        min(page.width, max(right) + 20),
                        min(page.height, max(bottom) + 15),
                    )
                ).save(dest / f"{p}-{i}.png")
    grid.save(dest / "top20.png")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("census", type=Path)
    ap.add_argument("frozen", type=Path)
    ap.add_argument("--private", type=Path)
    opt = ap.parse_args()
    _, refs = archive(scoring=True)
    results = inspect(json.loads(opt.frozen.read_text()), refs, opt.census)
    if opt.private:
        sheets(results, opt.private)
    print(json.dumps(results, indent=2))
