"""Rebuild new-word components from development camera files, outside Git."""

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "89-forecast"
ROOT = HERE.parents[2]
sys.path.insert(0, str(PREVIOUS))
import samples89 as s  # noqa: E402


def inventory():
    doubts = {
        (r["page"], r["line"], r["k"])
        for r in json.loads((ROOT / "config/label_doubts.json").read_text())["words"]
    }
    with (PREVIOUS / "controls.tsv").open() as f:
        seen = {r["word"] for r in csv.DictReader(f, delimiter="\t")} | set(s.OPTIONS)
    records = defaultdict(list)
    with (ROOT / "transcription/occurrences.tsv").open() as f:
        for r in csv.DictReader(f, delimiter="\t"):
            key = tuple(int(r[k]) for k in ("page", "line", "word"))
            if (
                key[0] in s.edge.RESERVED | {68}
                or r["alignment"] != "hand"
                or key in doubts
            ):
                continue
            w = r["norm"]
            if w not in seen and w.isalpha() and len(w) >= 3:
                records[w].append((key, tuple(map(int, r["bbox"].split(",")))))
    keep = {w for w, items in records.items() if len({k[0] for k, _ in items}) >= 2}
    pairs = sorted((w, w + end) for w in keep for end in "nser" if w + end in keep)
    pages = defaultdict(list)
    for w in sorted({v for group in pairs for v in group}):
        for (p, r, k), box in records[w]:
            pages[p].append((f"{p:03}.{r:02}.{k:02}", w, box))
    return pairs, pages


def collect(path, workers):
    if path.exists() or path.resolve().is_relative_to(ROOT):
        raise ValueError("use a new npz outside the checkout")
    records = s.edge.inventory()
    pairs, pages = inventory()
    tasks = [(records[p], pages[p]) for p in sorted(pages)]
    meta = {}
    arrays = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for group in pool.map(s.words, tasks):
            for k, w, b, status, tile in group:
                meta[k] = [w, b, status]
                if tile is not None:
                    arrays[k] = tile
    print(
        len(pairs),
        "pairs",
        len(tasks),
        "pages",
        len(meta),
        "positions",
        Counter(d[2] for d in meta.values()),
    )
    arrays["metadata"] = np.array(json.dumps(meta, sort_keys=True))
    with path.open("xb") as f:
        np.savez_compressed(f, **arrays)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--workers", type=int, default=3)
    opts = parser.parse_args()
    collect(opts.path, opts.workers)
