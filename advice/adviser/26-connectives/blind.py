"""Private, shuffled plates. Keep the answer key and earlier proposals separate."""

import argparse
import json
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from match import CONTROLS, load


def groups():
    # Keep several formula symbols and several unknown queries on the same plate.
    a = [(49, i) for i in [195, 234, 261, 272]] + [
        (7, 132),
        (62, 183),
        (62, 184),
        (50, 117),
    ]
    for symbol in CONTROLS:
        for page, ids in CONTROLS[symbol].items():
            a.extend((page, i) for i in ids[:3])
    b = [(49, i) for i in [177, 192, 230, 263, 278]] + [
        (50, 118),
        (62, 187),
        (81, 298),
        (82, 235),
        (104, 317),
    ]
    return {"A": a, "B": b}


def make(out, seed):
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    r = out / "reader"
    r.mkdir()
    raw = load()
    key = {}
    randomizer = random.Random(seed)
    for name, pool in groups().items():
        randomizer.shuffle(pool)
        cell = 175
        plate = Image.new("L", (5 * cell, ((len(pool) + 4) // 5) * cell), 255)
        draw = ImageDraw.Draw(plate)
        for i, k in enumerate(pool):
            lab = f"{name}{i + 1:02d}"
            key[lab] = k
            mask, scale, _ = raw[k]
            h, w = mask.shape
            factor = min(53 / scale, 135 / max(h, w))
            shape = Image.fromarray(((~mask) * 255).astype(np.uint8)).resize(
                (round(w * factor), round(h * factor)), Image.Resampling.LANCZOS
            )
            x, y = i % 5 * cell, i // 5 * cell
            draw.text((x + 7, y + 6), lab, fill=50, font_size=17)
            plate.paste(
                shape,
                (
                    x + (cell - shape.width) // 2,
                    y + 24 + (cell - 24 - shape.height) // 2,
                ),
            )
        plate.save(r / f"{name}.png")
    (out / "key.json").write_text(json.dumps(key, indent=2))
    (r / "task.txt").write_text(
        "Group the outlines on each sheet by the sign you think was written. State one distinguishing stroke and any ambiguous cases. Give the groupings first, then any proposed names. The outlines are isolated components and some may be incomplete.\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    opt = parser.parse_args()
    make(opt.out, opt.seed)
