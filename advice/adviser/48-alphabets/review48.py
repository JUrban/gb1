"""Create local review strips only from the predicted pages."""

import argparse
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "14-reread"))
from geometry import ROOT, from_original

PANELS = {119: [(16, 16), (19, 20)], 41: [(4, 5)], 65: [(4, 5)]}


def build(dest):
    if dest.resolve().is_relative_to(ROOT):
        raise ValueError("keep the crops outside the checkout")
    pages = {
        r["page"]: r
        for r in json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    }
    pins = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    dest.mkdir(mode=0o700, parents=True, exist_ok=False)
    for p, ranges in PANELS.items():
        im = Image.fromarray(from_original(pages[p]))
        for i, j in ranges:
            boxes = pins[f"{p:03d}"]["rows"][i : j + 1]
            x, y, u, v = zip(*boxes, strict=True)
            cut = (
                max(0, min(x) - 30),
                max(0, min(y) - 32),
                min(im.width, max(u) + 30),
                min(im.height, max(v) + 24),
            )
            im.crop(cut).save(dest / f"p{p}_{i}_{j}.png")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("dest", type=Path)
    build(ap.parse_args().dest)
