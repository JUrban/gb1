"""Side-by-side visual audit of the first ten hits and the reversed control on 81."""

import argparse
import json
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "advice/adviser/32-avoidance"))
from inventory import from_original, manifest


def bounds(keys, record, side):
    p, r = record[side]
    selected = keys[
        (keys[:, 0] == p)
        & (keys[:, 1] == r)
        & (keys[:, 2] == 1)
        & np.isin(keys[:, 3], record[side + "_cc"])
    ]
    if len(selected) != 3:
        raise ValueError("CC identity changed")
    x, y = selected[:, 4:6].min(0)
    u, v = selected[:, 6:8].max(0)
    return p, (int(x) - 10, int(y) - 13, int(u) + 10, int(v) + 13)


def packet(keys, dest, seed, images):
    if dest.resolve().is_relative_to(ROOT):
        raise ValueError("keep the images private")
    dest.mkdir(mode=0o700, parents=True, exist_ok=False)
    read = dest / "reader"
    read.mkdir()
    table = json.loads((Path(__file__).parent / "proposals.json").read_text())
    cases = table["forward"]["top10"] + [table["reverse"]["top10"][0]]
    rng = random.Random(seed)
    rng.shuffle(cases)
    patches = {}
    for j, row in enumerate(cases):
        for side in ["q", "g"]:
            p, b = bounds(keys, row, side)
            patch = images[p].crop(b)
            patch.thumbnail((512, 190))
            patches[j, side] = patch
    sheet = Image.new("RGB", (1100, len(cases) * 213), "white")
    d = ImageDraw.Draw(sheet)
    key = {}
    for j, row in enumerate(cases):
        tag = f"M{j + 1}"
        d.text((0, 213 * j), tag, fill="black", font_size=21)
        sides = ["q", "g"]
        rng.shuffle(sides)
        key[tag] = [row[s] for s in sides]
        for col, side in enumerate(sides):
            im = patches[j, side]
            sheet.paste(
                im, (col * 550 + (550 - im.width) // 2, j * 213 + 210 - im.height)
            )
    sheet.save(read / "matches.png")
    (read / "read.txt").write_text(
        "Which signs in each pair match, if any? Is the order the same? There may be parts of words. Report discrepancies and then any German readings.\n"
    )
    (dest / "key.json").write_text(json.dumps(key, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("inventory", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--seed", type=int, required=True)
    opt = p.parse_args()
    with np.load(opt.inventory) as f:
        keys = f["keys"]
    table = json.loads((Path(__file__).parent / "proposals.json").read_text())
    pages = {
        v[side][0]
        for v in table["forward"]["top10"] + [table["reverse"]["top10"][0]]
        for side in ("q", "g")
    }
    packet(
        keys,
        opt.out,
        opt.seed,
        {
            r["page"]: Image.fromarray(from_original(r))
            for r in manifest()
            if r["page"] in pages
        },
    )
