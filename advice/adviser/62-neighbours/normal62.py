"""Post-score comparison with Normalform and Form in the annotated gallery."""

import argparse
import csv
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "61-disputes"))
from hertz61 import EXCLUDE, ROOT, from_original, measure, render, segment_page


def jobs():
    files = ROOT / "annotations"
    pin = json.loads((files / "row_boxes.json").read_text())["pages"]
    records = {
        r["page"]: r for r in json.loads((files / "pages_manifest.json").read_text())
    }
    items = defaultdict(list)
    with (ROOT / "transcription/occurrences.tsv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            p, r, k = (int(row[s]) for s in ("page", "line", "word"))
            if p in EXCLUDE or (p, r) == (22, 20) or row["alignment"] != "hand":
                continue
            w = row["norm"]
            if w not in {"normal", "normalform", "form"} and (
                p != 10
                or r not in {10, 14}
                or w not in {"konjunktiven", "disjunktiven", "ausgezeichneten"}
            ):
                continue
            x, _, u, _ = map(int, row["bbox"].split(","))
            items[p].append((r, k, w, x, u))
    for p, data in items.items():
        yield records[p], pin[f"{p:03d}"]["rows"], data


def parts(job):
    rec, pin, items = job
    cv2.setNumThreads(1)
    seg = segment_page(from_original(rec))
    out = {}
    for r, k, w, x, u in items:
        line = seg["lines"][r]
        assert pin[r] == [line.x0, line.y0, line.x1, line.y1]
        boxes = []
        for i in line.cc:
            left, _, width, height, ink = map(int, seg["stats"][i, :5])
            if x * 2 <= 2 * left + width < u * 2 and height >= 25 and ink >= 150:
                boxes.append([left - x, width, height, ink])
        out[f"{rec['page']:03d}.{r:02d}.{k:02d}"] = {
            "word": w,
            "width": u - x,
            "parts": sorted(boxes),
        }
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sheet", type=Path)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    tasks = list(jobs())
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        out = {k: v for block in pool.map(parts, tasks) for k, v in block.items()}
        if args.sheet:
            gallery = [row for block in pool.map(measure, tasks) for row in block]
            render(args.sheet, gallery)
    print(json.dumps(out, indent=2, sort_keys=True))
