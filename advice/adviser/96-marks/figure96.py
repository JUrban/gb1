"""Plot four location decisions as connected-component maps outside Git."""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import collect96 as c


def render(folder, out):
    if out.resolve().is_relative_to(c.ROOT) or out.exists():
        raise ValueError("choose a new PNG outside Git")
    meta = json.loads((folder / "index.json").read_text())
    inventory = c.d.c.s.edge.inventory()
    canvas = Image.new("RGB", (1360, 1212), "#f4f6f6")
    draw = ImageDraw.Draw(canvas)
    ink = "#142f42"
    teal = "#006a68"
    rust = "#b34212"

    def label(x, y, text, sz, color=ink, bold=False):
        name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        font = ImageFont.truetype(name, sz)
        draw.text((x, y), text, fill=color, font=font)

    label(
        50,
        32,
        "BERNAYS     /     1929–30      •      READING SHORT WORDS",
        18,
        teal,
        True,
    )
    label(48, 70, "Which mark is the word?", 44, ink, True)
    label(50, 140, "Largest component", 22, teal, True)
    label(340, 140, "Smaller candidate", 22, rust, True)
    label(640, 140, "Other ink in the same window", 22, "#626e7a", True)

    cases = [
        (
            "006.07.06",
            1,
            984,
            812,
            "6.07     (zwei Pferde …",
            "Both sets read the smaller mark as wie.",
            "The index says zwei on both lines.",
        ),
        (
            "006.08.06",
            1,
            947,
            990,
            "6.08     (zwei Pferde …",
            "Each set reads zwei on the largest mark",
            "and wie on the smaller one.",
        ),
        (
            "023.20.03",
            2,
            473,
            2439,
            "23.20     sind noch andere …",
            "A long stroke wins by area. The smaller",
            "mark gives noch with both sets.",
        ),
        (
            "046.03.06",
            1,
            1143,
            312,
            "46.03     Oder …",
            "Both sets read the tiny mark as eine.",
            "The size check preserves oder.",
        ),
    ]
    masks = {}
    with np.load(folder / "tiles.npz", allow_pickle=False) as tiles:
        for i, (k, j, x, y, title, msg, cont) in enumerate(cases):
            p = int(k[:3])
            if p not in masks:
                masks[p] = c.d.c.s.mask(c.d.c.s.from_original(inventory[p]))
            mask = masks[p][y : y + 175, x : x + 300]
            rgb = np.full((*mask.shape, 3), 255, dtype=np.uint8)
            rgb[mask != 0] = [98, 110, 122]
            for n, clr in [(0, [0, 106, 104]), (j, [179, 66, 18])]:
                a, b, w, h, _ = meta[k]["components"][n]
                dx, dy = a - x, b - y
                x0, x1 = max(dx, 0), min(dx + w, 300)
                y0, y1 = max(dy, 0), min(dy + h, 175)
                local = tiles[f"{k}-{n}"][y0 - dy : y1 - dy, x0 - dx : x1 - dx] != 0
                assert local.any() and (mask[y0:y1, x0:x1][local] != 0).all()
                rgb[y0:y1, x0:x1][local] = clr
            u, v = 50 + 660 * (i % 2), 198 + 500 * (i // 2)
            label(u, v, title, 25, ink, True)
            canvas.paste(
                Image.fromarray(rgb).resize((600, 350), Image.Resampling.NEAREST),
                (u, v + 46),
            )
            label(u, v + 410, msg, 22)
            label(u, v + 443, cont, 22)
    canvas.save(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    render(args.folder, args.output)
