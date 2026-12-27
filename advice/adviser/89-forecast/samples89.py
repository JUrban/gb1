"""Collect direct camera components for 68.23 and other indexed words."""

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
sys.path.insert(0, str(HERE.parent / "88-margins"))
sys.path.insert(0, str(HERE.parent / "14-reread"))
import margins88 as edge  # noqa: E402
from geometry import from_original  # noqa: E402

OPTIONS = ("umformung", "formeln", "importation", "exportation")


def inventory():
    doubts = {
        (w["page"], w["line"], w["k"])
        for w in json.loads((ROOT / "config/label_doubts.json").read_text())["words"]
    }
    by_word = defaultdict(list)
    with (ROOT / "transcription/occurrences.tsv").open() as f:
        for r in csv.DictReader(f, delimiter="\t"):
            key = tuple(int(r[k]) for k in ("page", "line", "word"))
            if (
                key[0] in edge.RESERVED | {68}
                or key in doubts
                or r["alignment"] != "hand"
            ):
                continue
            w = r["norm"]
            if w in OPTIONS or (
                w.isalpha() and 5 <= len(w) <= 16 and w.endswith(("ung", "n"))
            ):
                by_word[w].append((key, tuple(map(int, r["bbox"].split(",")))))
    by_page = defaultdict(list)
    for w, records in by_word.items():
        if w in OPTIONS or (len(records) >= 4 and len({a[0] for a, b in records}) >= 2):
            for (p, r, k), box in records:
                by_page[p].append((f"{p:03}.{r:02}.{k:02}", w, box))
    return by_page


def mask(rgb):
    return edge.ink_mask(edge.darkness(rgb))


def words(job):
    rec, windows = job
    if rec["page"] in edge.RESERVED | {68}:
        raise ValueError("wrong reference page")
    ink = mask(from_original(rec))
    _, lab, stats, _ = cv2.connectedComponentsWithStats(ink)
    # A sign can run past one side of the interval. Retain its entire
    # component, but require the centre of its box to lie inside.
    x, y, w, h, area = stats.T
    selected = []
    for key, word, (a, b, c, d) in windows:
        ii = np.flatnonzero(
            (2 * a <= 2 * x + w)
            & (2 * x + w < 2 * c)
            & (2 * b <= 2 * y + h)
            & (2 * y + h < 2 * d)
            & (w >= 6)
            & (h >= 6)
            & (area >= 60)
        )
        ii = ii[ii != 0]
        winner = int(ii[area[ii].argmax()]) if len(ii) else None
        selected.append((key, word, winner))
    counts = Counter(i for _, _, i in selected)
    result = []
    for key, word, i in selected:
        status = "ok"
        tile = None
        box = None
        if i is None:
            status = "empty"
        else:
            a, b, u, v = map(int, stats[i, :4])
            box = [a, b, u, v]
            if counts[i] > 1:
                status = "shared"
            elif a == 0 or b == 0 or a + u == ink.shape[1] or b + v == ink.shape[0]:
                status = "clipped"
            else:
                tile = (lab[b : b + v, a : a + u] == i).astype(np.uint8)
        result.append((key, word, box, status, tile))
    return result


def query():
    # No lower pixels used to threshold, select or connect the old ink.
    rec = edge.inventory()[68]
    rgb, valid = edge.extend(rec)
    original = rgb[edge.PAD : -edge.PAD]
    upper = mask(original)[2720:, 1500:1685]
    lower = mask(rgb)[edge.PAD + 2800 : edge.PAD + 2840, 1500:1685]
    if not valid[edge.PAD + 2800 : edge.PAD + 2840, 1500:1685].all():
        raise ValueError("missing source pixels")
    return upper, lower


def write(path, workers):
    if path.resolve().is_relative_to(ROOT) or path.exists():
        raise ValueError("choose a new .npz file outside the repository")
    pages = edge.inventory()
    by_page = inventory()
    jobs = [(pages[p], rows) for p, rows in sorted(by_page.items())]
    top, below = query()
    data = {"top": top, "below": below}
    metadata = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for group in pool.map(words, jobs):
            for k, w, b, status, tile in group:
                metadata[k] = (w, b, status)
                if tile is not None:
                    data[k] = tile
    data["metadata"] = np.array(json.dumps(metadata, sort_keys=True))
    with path.open("xb") as f:
        np.savez_compressed(f, **data)
    print(len(jobs), "pages", len(metadata), "locations", len(data) - 3, "templates")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("private_npz", type=Path)
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()
    write(args.private_npz, args.workers)
