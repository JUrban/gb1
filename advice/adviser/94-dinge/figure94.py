"""Render a diagnostic figure from measured components outside the repository."""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import robust94 as r


def figure(folder, path):
    if path.resolve().is_relative_to(r.c.ROOT) or path.exists():
        raise ValueError("choose a new external PNG")
    ink, accent, muted = "#182E37", "#02766D", "#48606A"
    bg = Image.new("RGB", (1230, 960), "#F9F8F4")
    draw = ImageDraw.Draw(bg)

    def label(at, s, sz, colour=ink, bold=False):
        font = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        draw.text(at, s, font=ImageFont.truetype(font, sz), fill=colour)

    label((52, 35), "BERNAYS    /    1929–30    /    PAGE 108", 19, accent, True)
    label((50, 73), "Two parallel lines repeat the same contrast", 42, ink, True)
    label(
        (52, 139),
        "Both B outlines extend farther after the descent. The transcription gives Dinge in all four places.",
        22,
    )
    label((52, 200), "Line", 21, muted, True)
    label((248, 200), "After A", 22, ink, True)
    label((750, 200), "After B", 22, ink, True)

    def rule(y):
        draw.line([(52, y), (1175, y)], fill="#C0CECA", width=2)

    with np.load(folder / "tiles.npz", allow_pickle=False) as tiles:

        def show(key, x, y):
            a = tiles[key]
            h, w = a.shape
            run = r.remaining(a, 0.50)
            edge = w - round(run * h)
            # Two colours on the unchanged connected component. Common 2x scale.
            rgb = np.full((h, w, 3), (249, 248, 244), dtype=np.uint8)
            rgb[a > 0] = (24, 46, 55)
            rgb[(a > 0) & (np.arange(w) >= edge)] = (2, 118, 109)
            bg.paste(
                Image.fromarray(rgb).resize((2 * w, 2 * h), Image.Resampling.NEAREST),
                (x, y + 60 - h),
            )
            label((x + 300, y + 39), f"{run:.2f}", 32, accent, True)

        for n, (a, b) in enumerate(
            [("108.13.08", "108.13.13"), ("108.14.07", "108.14.12")]
        ):
            y = 245 + 166 * n
            rule(y)
            label((55, y + 61), str(13 + n), 27, muted, True)
            show(a, 248, y + 22)
            show(b, 750, y + 22)
        rule(578)
        label((52, 604), "Controls", 21, muted, True)
        label((248, 604), "108.12    Dinge", 22, ink, True)
        label((750, 604), "123.04    Dingen", 22, ink, True)
        show("108.12.04", 248, 650)
        show("123.04.02", 750, 650)
    rule(801)
    label(
        (52, 830),
        "Teal shows the run after the last mid-height crossing, measured in outline heights.",
        22,
        accent,
        True,
    )
    label(
        (52, 873),
        "The colour boundary is a measurement aid. The extra stroke could reflect the ending or its position.",
        21,
        muted,
    )
    label(
        (52, 913),
        "Hs 973:212    •    Camera ink components at the same scale    •    Approximate placement on line 14",
        17,
        muted,
    )
    bg.save(path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("png", type=Path)
    args = ap.parse_args()
    figure(args.folder, args.png)
