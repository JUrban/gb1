"""Recreate private reading strips and aligned comparison cuts from the original scans."""

import argparse
import csv
import json
import sys
from pathlib import Path

from PIL import Image

from signs47 import FOCUS, OUT, ROOT, loc

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "14-reread"))
from geometry import from_original

PANELS = [
    (10, 6, 9),
    (10, 11, 13),
    (10, 14, 19),
    (41, 10, 14),
    (38, 13, 14),
    (18, 2, 2),
]
COMPARE = [
    *FOCUS,
    (10, 13, 0),
    (10, 13, 1),
    (10, 8, 1),
    (18, 2, 1),
    (18, 2, 3),
    (38, 14, 2),
    (21, 16, 5),
    (23, 6, 2),
    (23, 22, 10),
    (24, 8, 5),
    (7, 7, 2),
    (42, 19, 2),
    (68, 7, 0),
    (13, 20, 0),
    (84, 17, 5),
    (98, 8, 6),
    (37, 16, 3),
]


def build(dest):
    if dest.resolve().is_relative_to(ROOT):
        raise ValueError("keep review images private")
    dest.mkdir(parents=True, mode=0o700, exist_ok=False)
    with (ROOT / "transcription/occurrences.tsv").open() as f:
        boxes = {
            k: tuple(map(int, r["bbox"].split(",")))
            for r in csv.DictReader(f, delimiter="\t")
            if (k := tuple(int(r[t]) for t in ("page", "line", "word"))) in COMPARE
        }
    if set(boxes) != set(COMPARE):
        raise ValueError("index changed")
    manifest = {
        r["page"]: r
        for r in json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    }
    pins = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    pages = {k[0] for k in [*COMPARE, *PANELS]}
    if not pages.isdisjoint(OUT):
        raise ValueError("page outside study")
    for p in sorted(pages):
        img = Image.fromarray(from_original(manifest[p]))
        for page, start, stop in PANELS:
            if page == p:
                rows = pins[f"{page:03d}"]["rows"][start : stop + 1]
                x, y, u, v = map(list, zip(*rows, strict=True))
                img.crop(
                    (
                        max(0, min(x) - 38),
                        min(y) - 28,
                        min(img.width, max(u) + 38),
                        max(v) + 28,
                    )
                ).save(dest / (loc((page, start, stop)) + ".png"))
        for k, (x, y, u, v) in boxes.items():
            if k[0] == p:
                img.crop((max(0, x - 12), y, min(img.width, u + 12), v)).save(
                    dest / (loc(k) + ".png")
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dest", type=Path)
    build(parser.parse_args().dest)
