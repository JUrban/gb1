"""Compare the heading of 77 with indexed signs after scoring."""

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from diagonal49 import PAIR, offset, select
from search49 import ROOT, keep, metadata, units

QUERY = (77, 2, 1)


def compare(census):
    pg = metadata()
    with np.load(census) as f:
        k = f["keys"].tolist()
        by = defaultdict(dict)
        for j, (p, r, t, _, *box) in enumerate(k):
            if t and p in pg and keep((p, r)):
                by[p, r][j] = box
        data = {}
        with (ROOT / "transcription/occurrences.tsv").open() as fp:
            for rec in csv.DictReader(fp, delimiter="\t"):
                key = tuple(int(rec[q]) for q in ("page", "line", "word"))
                p, r, _i = key
                if p not in pg or not keep((p, r)) or rec["alignment"] != "hand":
                    continue
                w = rec["norm"]
                if w != "zur" and not (w in PAIR and pg[p] < 2):
                    continue
                b = list(map(int, rec["bbox"].split(",")))
                j = select(by[p, r], b[0], b[2])
                z = None if j is None else offset(by[p, r], j)
                data[key] = {
                    "key": list(key),
                    "word": w,
                    "box": b,
                    "position": None if z is None else round(z, 4),
                    "component": None if j is None else k[j][3],
                    "bounds": None if j is None else k[j][4:],
                    "index": j,
                }
        selected = [v["index"] for v in data.values() if v["index"] is not None]
        x = units(f["x"][selected].astype(float))
    if data[QUERY]["component"] != 8:
        raise ValueError("different query")
    scores = dict(
        zip(selected, x @ x[selected.index(data[QUERY]["index"])], strict=True)
    )
    for d in data.values():
        j = d.pop("index")
        d["cosine"] = round(float(scores[j]), 6) if j is not None else None
    wanted = [data[QUERY]] + [
        v for key, v in sorted(data.items()) if key != QUERY and v["word"] == "zur"
    ]
    if len(wanted) != 10:
        raise ValueError("zur inventory changed")
    for w in PAIR:
        pages = set()
        for v in sorted(
            (v for v in data.values() if v["word"] == w and v["position"] is not None),
            key=lambda d: (-d["cosine"], d["key"]),
        ):
            if v["key"][0] not in pages:
                wanted.append(v)
                pages.add(v["key"][0])
                if len(pages) == 3:
                    break
    if len(wanted) != 16:
        raise ValueError("missing controls")
    return wanted


def sheet(items, dest):
    from PIL import Image, ImageDraw

    sys.path.insert(0, str(ROOT / "advice/adviser/14-reread"))
    from geometry import from_original

    if dest.resolve().is_relative_to(ROOT):
        raise ValueError("private folder only")
    dest.mkdir(mode=0o700, exist_ok=False)
    board = Image.new("RGB", (1100, 4 * 215), "white")
    by_page = defaultdict(list)
    for i, d in enumerate(items):
        by_page[d["key"][0]].append((i, d))
    for page in json.loads((ROOT / "annotations/pages_manifest.json").read_text()):
        p = page["page"]
        if p not in by_page:
            continue
        img = Image.fromarray(from_original(page))
        if p == 77:
            img.crop((145, 45, 1000, 280)).save(dest / "heading.png")
        for i, d in by_page[p]:
            x, y, u, v = d["box"]
            a, b = (x + u) // 2, (y + v) // 2
            cut = img.crop((a - 134, b - 90, a + 134, b + 90)).convert("RGB")
            pen = ImageDraw.Draw(cut)
            for xpos in (134 + x - a, 134 + u - a):
                for j in (0, 164):
                    pen.line((xpos, j, xpos, j + 15), fill="red", width=2)
            left, top = (i % 4) * 275, (i // 4) * 215
            board.paste(cut, (left, top + 24))
            ImageDraw.Draw(board).text(
                (left, top), ".".join(map(str, d["key"])), fill="black", font_size=17
            )
    board.save(dest / "examples.png")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("census", type=Path)
    ap.add_argument("--private", type=Path)
    opt = ap.parse_args()
    items = compare(opt.census)
    if opt.private:
        sheet(items, opt.private)
    for d in items:
        print(
            ".".join(map(str, d["key"])),
            d["word"],
            d["component"],
            d["cosine"],
            d["position"],
            d["bounds"],
        )
