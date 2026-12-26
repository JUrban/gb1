"""Post-scoring check. Compare 4.18 to articles and a family of endings."""

import argparse
import csv
import json
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import median

import cv2
import numpy as np
from PIL import Image, ImageDraw

from ink61 import EXCLUDE, ROOT, from_original, paste, private, segment_page

QUERY = (4, 18, 3)


def selection():
    entries = defaultdict(list)
    with (ROOT / "transcription/occurrences.tsv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            p, r, k = (int(row[a]) for a in ("page", "line", "word"))
            if p in EXCLUDE or (p, r) == (22, 20) or row["alignment"] != "hand":
                continue
            if p == 4 and (p, r, k) != QUERY:
                continue
            w = row["norm"]
            if w in ("die", "der", "überlegung", "untersuchung") or w.endswith("ungen"):
                x, _, u, _ = map(int, row["bbox"].split(","))
                entries[p].append((r, k, w, x, u))
    return entries


def pick(boxes, ids, left, right):
    return max(
        (
            i
            for i in ids
            if i in boxes and 2 * left <= 2 * boxes[i][0] + boxes[i][2] < 2 * right
        ),
        key=lambda i: (boxes[i][2] * boxes[i][3], -i),
        default=None,
    )


def measure(task):
    rec, pin, items = task
    p = rec["page"]
    assert p not in EXCLUDE
    cv2.setNumThreads(1)
    seg = segment_page(from_original(rec))
    boxes = {
        int(i): tuple(map(int, seg["stats"][i, :4]))
        for line in seg["lines"]
        for i in line.cc
        if min(seg["stats"][i, 2:4]) >= 3 and seg["stats"][i, 4] >= 15
    }
    out = []
    for r, k, w, x, u in items:
        line = seg["lines"][r]
        assert pin[r] == [line.x0, line.y0, line.x1, line.y1]
        idx = pick(boxes, line.cc, x, u)
        ratio = None
        if idx is not None:
            ratio = boxes[idx][3] / median(
                h for j, (_, _, _, h) in boxes.items() if j != idx and h >= 15
            )
        im = None
        if w not in ("die", "der"):
            view = np.isin(seg["lab"][line.y0 : line.y1, x:u], line.cc)
            yy, xx = np.nonzero(view)
            if len(xx):
                cut = view[yy.min() : yy.max() + 1, xx.min() : xx.max() + 1]
                im = Image.fromarray((~cut).astype("uint8") * 255)
        out.append(((p, r, k), w, ratio, im))
    return out


def render(path, items):
    cards = [(key, w, im) for key, w, _, im in items if im is not None]
    cards.sort(key=lambda rec: (rec[0] != QUERY, rec[1], rec[0]))
    sheet = Image.new("L", (1320, 153 * ((len(cards) + 3) // 4)), 255)
    draw = ImageDraw.Draw(sheet)
    for j, ((p, r, _), w, im) in enumerate(cards):
        x = 330 * (j % 4)
        y = 153 * (j // 4)
        name = w.replace("ü", "ue")
        draw.text((x + 3, y + 3), f"{p}.{r:02} {name}", fill=0, font_size=16)
        paste(sheet, im, x + 6, y + 27, 310, 119)
    sheet.save(private(path))


def report(jobs, sheet=None):
    records = {
        r["page"]: r
        for r in json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    }
    pin = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    tasks = [
        (records[p], pin[f"{p:03d}"]["rows"], items) for p, items in selection().items()
    ]
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        items = [row for batch in pool.map(measure, tasks) for row in batch]
    if sheet:
        render(sheet, items)
    (target,) = [ratio for key, w, ratio, _ in items if key == QUERY]
    d = {"height_ratio": round(target, 4)}
    for word in ("der", "die", "-ungen", "überlegung", "untersuchung"):
        pairs = [
            (key[0], ratio)
            for key, w, ratio, _ in items
            if key != QUERY and (w.endswith("ungen") if word == "-ungen" else w == word)
        ]
        vals = [s for _, s in pairs if s is not None]
        d[word] = {
            "n": len(pairs),
            "measured": len(vals),
            "pages": len({p for p, s in pairs if s is not None}),
            "median": round(median(vals), 4) if vals else None,
            "at_least_target": sum(s >= target for s in vals),
        }
    return d


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--sheet", type=Path)
    args = ap.parse_args()
    print(
        json.dumps(
            report(args.jobs, args.sheet), sort_keys=True, ensure_ascii=False, indent=2
        )
    )
