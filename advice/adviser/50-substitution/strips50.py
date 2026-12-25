"""Make local contact strips for physical review, without any reading on the images."""

import argparse
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "14-reread"))
from geometry import from_original

RANGES = {
    30: [(8, 13)],
    53: [(1, 3), (7, 11)],
    89: [(8, 8)],
    118: [(2, 4), (8, 10), (17, 18)],
}


def render(dest):
    if dest.resolve().is_relative_to(ROOT):
        raise ValueError("keep all images outside checkout")
    dest.mkdir(mode=0o700, exist_ok=False)
    manifest = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    records = {v["page"]: v for v in manifest}
    rows = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    for p, ranges in RANGES.items():
        im = Image.fromarray(from_original(records[p]))
        for a, b in ranges:
            coords = rows[f"{p:03}"]["rows"][a : b + 1]
            x, y, u, v = zip(*coords, strict=True)
            rect = [
                max(min(x) - 32, 0),
                max(min(y) - 32, 0),
                min(max(u) + 32, im.width),
                min(max(v) + 32, im.height),
            ]
            im.crop(rect).save(dest / f"{p}-{a}.png")
            print(p, a, b, rect)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("dest", type=Path)
    render(ap.parse_args().dest)
