"""Extract every eligible component from indexed short-word windows. Private cache."""

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "95-position"))
import diagnose95 as d  # noqa: E402

EXCLUDE = d.c.EXCLUDE | {89}


def inventory():
    photos = d.c.s.edge.inventory()
    flags = {
        (w["page"], w["line"], w["k"])
        for w in json.loads((ROOT / "config/label_doubts.json").read_text())["words"]
    }
    pages = defaultdict(list)
    with (ROOT / "transcription/occurrences.tsv").open() as f:
        for r in csv.DictReader(f, delimiter="\t"):
            p, j, k = address = tuple(int(r[t]) for t in ("page", "line", "word"))
            key = f"{p:03}.{j:02}.{k:02}"
            w = r["norm"]
            if (
                (p in EXCLUDE and key not in d.IST)
                or address in flags
                or r["alignment"] != "hand"
            ):
                continue
            if w.isalpha() and 2 <= len(w) <= 5:
                pages[p].append(
                    dict(
                        key=key,
                        word=w,
                        written=r["written"],
                        bbox=r["bbox"],
                        photo=photos[p]["photo"],
                        logp=float(r["logp"]),
                    )
                )
    return pages


def extract(job):
    page, rows = job
    mask = d.c.s.mask(d.c.s.from_original(page))
    _, lab, stats, _ = cv2.connectedComponentsWithStats(mask)
    output = []
    for row in rows:
        tiles = d.candidates(lab, stats, row)
        items = []
        for (x, y, w, h, n), a in tiles:
            if x * y == 0 or x + w == mask.shape[1] or y + h == mask.shape[0]:
                continue
            items.append(((x, y, w, h, n), a))
        output.append((row, items))
    # One patch cannot be a candidate for two different word locations.
    count = Counter(box for row, items in output for box, _ in items)
    return [
        (row, [(box, tile) for box, tile in items if count[box] == 1])
        for row, items in output
    ]


def build(folder, workers):
    if folder.resolve().is_relative_to(ROOT):
        raise ValueError("choose a new external directory")
    folder.mkdir(parents=True, exist_ok=False)
    pages = d.c.s.edge.inventory()
    jobs = [(pages[p], r) for p, r in sorted(inventory().items())]
    meta = {}
    arrays = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for rows in pool.map(extract, jobs):
            for row, items in rows:
                k = row["key"]
                if k in meta:
                    raise ValueError(k)
                meta[k] = {**row, "components": [box for box, t in items]}
                for i, (_box, tile) in enumerate(items):
                    arrays[f"{k}-{i}"] = tile
    (folder / "index.json").write_text(json.dumps(meta, sort_keys=True))
    np.savez_compressed(folder / "tiles.npz", **arrays)
    print(len(jobs), "pages", len(meta), "words", len(arrays), "components")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()
    build(args.folder, args.workers)
