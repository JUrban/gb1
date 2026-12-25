"""Private shuffled comparison, then parallel phrases, then the mathematical passage."""

import argparse
import json
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from loops import ALL, ROOT, mapping

PHRASES = {
    "117.11": (117, 456, 1336, 808, 1495),
    "117.14": (117, 140, 1756, 476, 1900),
    "117.12": (117, 1025, 1515, 1356, 1621),
    "60.22": (60, 635, 2286, 1042, 2458),
    "69.18": (69, 274, 2057, 781, 2207),
    "74.03": (74, 350, 112, 711, 262),
    "74.04": (74, 775, 251, 1303, 402),
    "75.25": (75, 944, 2637, 1395, 2798),
    "95.05": (95, 460, 565, 903, 738),
    "44.29": (44, 1319, 2382, 1866, 2512),
    "108.13": (108, 1500, 1565, 1945, 1710),
    "57.10": (57, 430, 1194, 732, 1406),
}
PAGE = (117, 45, 830, 1968, 2606)


def make(keys, photos, dest, seed):
    if dest.resolve().is_relative_to(ROOT) or photos.resolve().is_relative_to(ROOT):
        raise ValueError("use a private directory")
    dest.mkdir(mode=0o700, parents=True, exist_ok=False)
    first, second, third = [dest / n for n in ("marks", "phrases", "context")]
    for d in (first, second, third):
        d.mkdir()
    rng = random.Random(seed)
    answer = {}

    def read(b):
        p, *box = b
        with Image.open(photos / f"{p}.png") as page:
            return page.crop(box)

    where = mapping(keys)
    order = list(ALL)
    rng.shuffle(order)
    sheet = Image.new("RGB", (4 * 320, 6 * 121), "white")
    pen = ImageDraw.Draw(sheet)
    for i, k in enumerate(order):
        label = f"M{i + 1:02d}"
        answer[label] = k
        x, y, u, v = map(int, keys[where[k], 4:])
        ink = read((k[0], x - 5, y - 6, u + 5, v + 6))
        ink = ink.resize((ink.width * 2, ink.height * 2), Image.Resampling.LANCZOS)
        start, top = i % 4 * 320, i // 4 * 121
        pen.text((start + 2, top), label, fill="black", font_size=17)
        sheet.paste(
            ink, (start + (320 - ink.width) // 2, top + (137 - ink.height) // 2)
        )
    sheet.save(first / "sheet.png")
    (first / "read.txt").write_text(
        "Group marks which share a form. Describe the strokes that support your groups. Where are you unsure? Some marks may form part of a larger unit.\n"
    )
    order = list(PHRASES)
    rng.shuffle(order)
    for i, k in enumerate(order):
        label = f"T{i + 1:02d}"
        answer[label] = k
        read(PHRASES[k]).save(second / f"{label}.png")
    (second / "read.txt").write_text(
        "Read the fragments literally. Which earlier groups apply? Identify repeated units, giving alternatives for doubtful endings.\n"
    )
    read(PAGE).save(third / "passage.png")
    (third / "read.txt").write_text(
        "Read the German from the large formula to the quoted words. Then read the definition below and propose any revisions, keeping the visible forms distinct from your expansions.\n"
    )
    (dest / "key.json").write_text(json.dumps(answer, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("inventory", type=Path)
    p.add_argument("photos", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--seed", type=int, required=True)
    opt = p.parse_args()
    with np.load(opt.inventory) as f:
        make(f["keys"], opt.photos, opt.out, opt.seed)
