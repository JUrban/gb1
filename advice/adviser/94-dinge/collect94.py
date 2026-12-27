"""Index and shuffle the requested ink examples. Keep all pixels outside Git."""

import argparse
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "89-forecast"))
import samples89 as s  # noqa: E402

FOCUS = {"dinge", "dingen"}
TILDE = {"108.14.07", "108.14.12"}
TARGETS = TILDE | {"108.13.08", "108.13.13"}
GALLERY = {"046.02.03", "046.03.09", "088.11.03", "088.17.04"}
SKIP = s.edge.RESERVED | {68}


def inventory():
    doubts = {
        (w["page"], w["line"], w["k"])
        for w in json.loads((ROOT / "config/label_doubts.json").read_text())["words"]
    }
    words = defaultdict(list)
    with (ROOT / "transcription/occurrences.tsv").open() as f:
        for r in csv.DictReader(f, delimiter="\t"):
            p, j, k = addr = tuple(int(r[t]) for t in ("page", "line", "word"))
            key = f"{p:03}.{j:02}.{k:02}"
            if p in SKIP or addr in doubts:
                continue
            if r["alignment"] != "hand" and not (
                key in TILDE and r["alignment"] == "hand~"
            ):
                continue
            w = r["norm"]
            if not w.isalpha() or len(w) < 3 or (p in (108, 123) and w not in FOCUS):
                continue
            words[w].append((p, key, tuple(map(int, r["bbox"].split(",")))))
    bases = sorted(
        w for w in words if w not in FOCUS and w.endswith("e") and w + "n" in words
    )
    pages = defaultdict(list)
    for w in sorted(FOCUS | set(bases) | {x + "n" for x in bases}):
        for p, key, box in words[w]:
            pages[p].append((key, w, box))
    return bases, pages


def panel_ids(metadata):
    ids = sorted(k for k, v in metadata.items() if v["word"] in FOCUS)
    random.Random(94083).shuffle(ids)
    return ids


def sheet(tiles, ids, path):
    out = Image.new("L", (3 * 260, ((len(ids) + 2) // 3) * 176), 255)
    draw = ImageDraw.Draw(out)
    for i, key in enumerate(ids):
        x, y = (i % 3) * 260, (i // 3) * 176
        draw.text((x + 10, y + 7), f"{i + 1:02}", fill=0)
        if key not in tiles:
            draw.text((x + 80, y + 65), "missing", fill=0)
            continue
        im = Image.fromarray(255 - tiles[key] * 255)
        scale = min(228 / im.width, 132 / im.height)
        im = im.resize(
            (round(im.width * scale), round(im.height * scale)),
            Image.Resampling.NEAREST,
        )
        out.paste(im, (x + (260 - im.width) // 2, y + 26 + (136 - im.height) // 2))
    out.save(path)


def build(folder, workers=3):
    if folder.resolve().is_relative_to(ROOT):
        raise ValueError("choose a new external directory")
    folder.mkdir(parents=True, exist_ok=False)
    bases, pages = inventory()
    records = s.edge.inventory()
    tasks = [(records[p], pages[p]) for p in sorted(pages)]
    tiles, meta = {}, {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for (rec, _), group in zip(tasks, pool.map(s.words, tasks), strict=True):
            for key, word, box, status, tile in group:
                if key in meta:
                    raise ValueError(key)
                meta[key] = dict(word=word, photo=rec["photo"], box=box, status=status)
                if tile is not None:
                    tiles[key] = tile
    np.savez_compressed(folder / "tiles.npz", **tiles)
    (folder / "index.json").write_text(json.dumps([bases, meta], sort_keys=True))
    ids = panel_ids(meta)
    sheet(tiles, ids, folder / "panel.png")
    print(len(bases), "control pairs", Counter(v["status"] for v in meta.values()))
    print(len(ids), "panel slots", sum(k in tiles for k in ids), "components")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    build(a.folder, a.workers)
