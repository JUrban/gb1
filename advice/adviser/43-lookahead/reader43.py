"""Private reader sheets with no page or word names in the filenames or images."""

import argparse
import json
import random
from pathlib import Path

from PIL import Image, ImageDraw

from collision43 import KITS, from_original, manifest

ROOT = KITS.parents[1]
# Deliberately keep the first pass on the entries at identical magnification.
STARTS = {
    "59.04": (1251, 393, 1380, 569, 1269),
    "76.20": (498, 1869, 627, 1970, 514),
    "17.13": (650, 1780, 778, 1962, 669),
}
# Include terminal strokes that extend beyond the approximate word boxes.
# Same size throughout this set, no scaling to fit.
FREI = {
    tag: (x, y, x + 237, y + 178)
    for tag, (x, y) in {
        "92.17": (1115, 2240),
        "92.02": (1050, 299),
        "114.02": (972, 317),
        "114.05": (1029, 784),
        "90.18": (953, 2036),
        "72.01": (1238, 154),
        "79.02": (925, 165),
    }.items()
}
EVIDENCE = [
    "58.19",
    "59.04",
    "76.20",
    "77.05",
    "77.09",
    "77.12",
    "17.13",
    "53.04",
    "57.08",
    "123.13",
    "87.16",
    "92.17",
    "114.02",
]


def sheet(items, width, height, columns):
    out = Image.new(
        "RGB",
        (width * columns, height * ((len(items) + columns - 1) // columns)),
        "white",
    )
    pen = ImageDraw.Draw(out)
    for j, (name, im) in enumerate(items):
        if im.width > width - 10 or im.height > height - 30:
            raise ValueError("panel too small")
        x = j % columns * width
        y = j // columns * height
        pen.text((x + 5, y + 2), name, fill="black", font_size=19)
        out.paste(im, (x + (width - im.width) // 2, y + height - 6 - im.height))
    return out


def build(out, seed):
    if out.resolve().is_relative_to(ROOT):
        raise ValueError("choose a new private folder outside the repo")
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    bypage = {r["page"]: r for r in manifest()}
    pin = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    rng = random.Random(seed)
    for sub in ["entries", "whole", "context"]:
        (out / sub).mkdir()
    key = {}

    def photo(loc):
        p = int(loc.split(".")[0])
        return Image.fromarray(from_original(bypage[p]))

    for letter, data in [("A", STARTS), ("B", FREI)]:
        order = list(data)
        rng.shuffle(order)
        first = []
        full = []
        for j, tag in enumerate(order):
            name = letter + str(j + 1)
            key[name] = tag
            x, y, r, b, *start = data[tag]
            im = photo(tag)
            if start:
                # Fixed width. Crop the last tail off vertically too.
                origin = start[0]
                baseline = {"59.04": 481, "76.20": 1941, "17.13": 1857}[tag]
                first.append(
                    (
                        name,
                        im.crop(
                            (origin - 6, baseline - 32, origin + 31, baseline + 34)
                        ),
                    )
                )
            full.append((name, im.crop((x, y, r, b))))
        if first:
            sheet(first, 105, 115, 3).save(out / "entries" / "open.png")
        sheet(full, 300, 290, 3 if letter == "A" else 4).save(
            out / "whole" / (letter + ".png")
        )
    clues = EVIDENCE.copy()
    rng.shuffle(clues)
    for i, tag in enumerate(clues):
        p, r = map(int, tag.split("."))
        name = f"C{i + 1:02d}"
        key[name] = tag
        im = photo(tag)
        rows = pin[f"{p:03d}"]["rows"]
        top = rows[r][1] - 35
        bottom = rows[r][3] + 35
        if tag == "76.20":
            bottom = 2053
        elif tag == "123.13":
            top = rows[12][1] - 10
        im.crop((0, max(0, top), im.width, min(im.height, bottom))).save(
            out / "context" / (name + ".png")
        )
    (out / "private.json").write_text(json.dumps(key, indent=2) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("--seed", type=int, required=True)
    a = p.parse_args()
    build(a.out, a.seed)
