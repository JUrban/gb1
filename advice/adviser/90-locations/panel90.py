"""Plot normalized ink predictions and two precommitted locations for three cases."""

import argparse
import csv
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from score90 import f, observed, q

CASES = [
    (
        "001.04.09",
        "welches",
        "A useful clue",
        "The boxes favor welche, as in durch welche eine Analogie.",
    ),
    (
        "100.13.08",
        "jeden",
        "A misleading clue",
        "The boxes favor jeden. The sentence continues with the feminine noun Formel.",
    ),
    (
        "120.04.07",
        "jeden",
        "Both predictions miss",
        "Both examples predict more ink on the right. The left box has more.",
    ),
]
NAVY = "#142f44"
TEAL = "#076456"
SLATE = "#415f74"
CORAL = "#c04721"


def plot(path, out):
    if out.exists() or out.resolve().is_relative_to(q.c.ROOT):
        raise ValueError("choose a new file outside the checkout")
    with (q.c.HERE / "questions.tsv").open() as stream:
        qs = {(r["query"], r["b"]): r for r in csv.DictReader(stream, delimiter="\t")}
    tiles, _, _ = q.load(path)
    canvas = Image.new("RGB", (1240, 1250), "white")
    pen = ImageDraw.Draw(canvas)

    def say(x, y, text, size, bold=False, color=NAVY):
        font = ImageFont.truetype(
            "DejaVuSans" + ("-Bold" if bold else "") + ".ttf", size
        )
        pen.text((x, y), text, font=font, fill=color, anchor="lt")

    say(
        36, 33, "BERNAYS   /   1929–30      •      HANDWRITING STUDY 90", 19, True, TEAL
    )
    say(34, 76, "Where should the hidden stroke appear?", 43, True)
    say(
        35,
        144,
        "The upper ink sets the fit. The two predictions select a pair of boxes before the green ink is shown.",
        21,
    )
    say(35, 184, "PREDICTION  A", 17, True, SLATE)
    say(432, 184, "PREDICTION  B", 17, True, SLATE)
    say(829, 184, "OBSERVATION", 17, True, TEAL)
    for j, (key, other, title, caption) in enumerate(CASES):
        row = qs[key, other]
        top, truth = observed(tiles[key])
        y = 224 + j * 337
        x0, y0 = int(row["x"]), int(row["y"])
        for i, side in enumerate(("a", "b", "query")):
            if i == 2:
                word = row["a"]
                source = key
                old, new = top, truth
            else:
                word = row[side]
                source = row["ref_" + side]
                reg = f.Fit(
                    0.0, *[int(row[w + "_" + side]) for w in ("width", "dx", "dy")]
                )
                old, new = f.predict(len(top), f.templates(tiles[source]), reg)
            page, line, _ = map(int, source.split("."))
            x = 35 + 397 * i
            say(x, y, f"{word}   ·   {page}.{line:02}", 23, True)
            # Keep a 32-row window above the cut, plus the complete hidden area.
            a = np.vstack(
                (np.pad(old, ((max(0, 32 - len(old)), 0), (0, 0)))[-32:], new)
            )
            bg = np.full((64, 96, 3), 248.0)
            bg[32:] = [228, 245, 240]
            fg = np.zeros_like(bg)
            fg[:32] = [16, 31, 44]
            fg[32:] = [0, 91, 76]
            weight = np.minimum(a * 1.16, 1)[:, :, None]
            img = Image.fromarray((fg * weight + bg * (1 - weight)).astype(np.uint8))
            canvas.paste(img.resize((360, 240), Image.Resampling.BILINEAR), (x, y + 35))
            pen.line((x, y + 155, x + 359, y + 155), fill="#77a091", width=1)
            for u in (x0, 96 - 12 - x0):
                x1 = x + round(u * 3.75)
                y1 = y + 155 + round(y0 * 3.75)
                pen.rectangle((x1, y1, x1 + 44, y1 + 29), outline=CORAL, width=2)
        say(35, y + 289, title, 19, True, TEAL)
        say(336, y + 289, caption, 19)
    with out.open("xb") as fp:
        canvas.save(fp, format="PNG")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("npz", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    plot(args.npz, args.output)
