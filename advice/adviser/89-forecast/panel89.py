"""Plot the measured ink masks and predictions outside the checkout."""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import compare89 as comp
import forecast89 as f
from samples89 import ROOT

DARK = "#162b3b"
TEAL = "#00655d"
SLATE = "#486072"
LIGHT = "#d6e0e5"


def draw(path, results, dest):
    if dest.resolve().is_relative_to(ROOT) or dest.exists():
        raise ValueError("use a new PNG outside the checkout")
    _, tiles, top, below = f.read(path)
    data = json.loads(results.read_text())
    plot = Image.new("RGB", (1200, 985), "white")
    pen = ImageDraw.Draw(plot)

    def label(x, y, words, size=20, bold=False, color=DARK):
        font = ImageFont.truetype(
            "DejaVuSans" + ("-Bold" if bold else "") + ".ttf", size
        )
        pen.text((x, y), words, font=font, fill=color, anchor="lt")

    label(32, 28, "BERNAYS   /   1929–30     •     PAGE 68, ROW 23", 18, True, TEAL)
    label(30, 65, "Which word predicts the missing strokes?", 40, True)
    label(
        32,
        130,
        "The black ink above the line determined the fit. Green shows what lay below the crop.",
        23,
    )
    label(32, 168, "Measured ink", 22, True)
    label(422, 168, "Umformung", 22, True)
    label(812, 168, "Formeln", 22, True)

    def raster(old, new, x, y):
        a = np.vstack((old, new))
        hue = np.zeros((*a.shape, 3))
        hue[: len(old)] = [19, 33, 43]
        hue[len(old) :] = [0, 99, 91]
        background = np.full_like(hue, 249)
        background[len(old) :] = [222, 244, 237]
        v = np.minimum(1, a * 1.22)[:, :, None]
        rgb = (background * (1 - v) + hue * v).astype(np.uint8)
        im = Image.fromarray(rgb).resize(
            (360, round(len(a) * 3.75)), Image.Resampling.BILINEAR
        )
        plot.paste(im, (x, y))
        line = y + round(len(old) * 3.75)
        pen.line((x, line, x + 359, line), fill="#6a928c", width=1)
        return y + im.height

    for mode, y, title in (
        ("full", 220, "Whole outline"),
        ("trim", 576, "First fifth hidden"),
    ):
        view, truth = comp.viewed(top, below, mode == "trim")
        label(32, y, title, 21, True)
        label(32, y + 26, "Normalized from page 68", 17, False, SLATE)
        raster(view, truth, 32, y + 55)
        for x, choice in zip((422, 812), comp.pair(data, mode), strict=True):
            p, r, k = map(int, choice["id"].split("."))
            label(x, y, f"Page {p}, row {r}", 21, True)
            label(
                x,
                y + 26,
                f"Fit before and after     {choice['cosine']:.3f}   →   {choice['complete']:.3f}",
                17,
                False,
                SLATE,
            )
            old, new = comp.forecast(tiles, choice, len(view))
            raster(old, new, x, y + 55)
    pen.line((32, 556, 1171, 556), fill=LIGHT, width=2)
    label(
        32,
        942,
        "Higher scores indicate a closer match. Each prediction stays fixed when the lower ink is revealed.",
        20,
        False,
        SLATE,
    )
    with dest.open("xb") as stream:
        plot.save(stream, format="PNG")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("private_npz", type=Path)
    ap.add_argument("results", type=Path)
    ap.add_argument("new_png", type=Path)
    args = ap.parse_args()
    draw(args.private_npz, args.results, args.new_png)
