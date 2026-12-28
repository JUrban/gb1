"""Plot the measured connected-component labels and the two accepted point pairs."""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import places99 as p


def render(out):
    if out.resolve().is_relative_to(p.ROOT) or out.exists():
        raise ValueError("Choose a new external PNG")
    img = Image.new("RGB", (1330, 1240), "#f6f7f7")
    g = ImageDraw.Draw(img)
    dark = "#112d3d"
    red = "#a63b14"
    teal = "#006760"

    def text(x, y, s, n, color=dark, bold=False):
        font = ImageFont.truetype(
            "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", n
        )
        g.text((x, y), s, fill=color, font=font)

    def panel(page, frame, origin, size, first, other):
        lab, st = p.ink(page)
        a, b = [p.lm.ink_at((lab, st), p.point(*point)) for point in (first, other)]
        x, y, w, h = frame
        band = lab[y : y + h, x : x + w]
        data = np.full((*band.shape, 3), 255, dtype=np.uint8)
        data[band > 0] = (47, 65, 76)
        data[band == a] = (166, 59, 20)
        if b != a:
            data[band == b] = (0, 103, 96)
        img.paste(Image.fromarray(data).resize(size, Image.Resampling.LANCZOS), origin)
        return a == b, st[a].tolist()

    text(49, 28, "BERNAYS     /     1929–30     •     FORMULA LETTERS", 18, teal, True)
    text(46, 65, "When two locations count as one", 43, dark, True)
    text(49, 136, "123.10    Separate letters, 63 pixels apart", 26, dark, True)
    same, _ = panel(
        123, (692, 1417, 235, 138), (50, 190), (470, 276), (777, 1468), (840, 1469)
    )
    if same:
        raise ValueError("unexpected join")
    text(562, 212, "The x and y have separate ink.", 26, dark, True)
    text(562, 270, "One point is on x. The other is on y.", 23)
    text(562, 313, "Allowing 40 pixels around each point makes", 23)
    text(562, 346, "them overlap. The current rule accepts the", 23)
    text(562, 379, "pair without checking the strokes.", 23)
    g.line((50, 494, 1280, 494), fill="#bdcacd", width=2)
    text(49, 520, "122.14    Two occurrences of x, 356 pixels apart", 26, dark, True)
    same, stats = panel(
        122, (130, 1755, 1865, 940), (50, 574), (1230, 620), (668, 2292), (1024, 2300)
    )
    if not same or stats[2:] != [1818, 878, 130009]:
        raise ValueError(stats)
    text(
        50,
        1199,
        "All orange ink is one connected component. Cancellation strokes join letters across four lines.",
        21,
        red,
        True,
    )
    img.save(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    render(parser.parse_args().output)
