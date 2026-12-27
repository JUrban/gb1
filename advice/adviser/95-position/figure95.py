"""Plot the measured candidates on thresholded source windows, outside Git."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import diagnose95 as d


def render(path):
    if path.resolve().is_relative_to(d.c.ROOT) or path.exists():
        raise ValueError("choose a new external PNG")
    out = Image.new("RGB", (1300, 1090), "#f8f7f2")
    draw = ImageDraw.Draw(out)
    dark = "#152f3b"
    good = "#006864"
    warn = "#a9411d"

    def label(x, y, msg, size, color=dark, bold=False):
        file = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        draw.text((x, y), msg, font=ImageFont.truetype(file, size), fill=color)

    labels = d.labels()

    def panel(p, x, y, windows):
        page = d.c.s.from_original(d.c.s.edge.inventory()[p])
        mask = d.c.s.mask(page)
        _, lab, stats, _ = d.cv2.connectedComponentsWithStats(mask)
        for sx, sy, w, h, keys in windows:
            tile = Image.fromarray(255 - mask[sy : sy + h, sx : sx + w]).resize(
                (w * 2, h * 2), Image.Resampling.NEAREST
            )
            out.paste(tile, (x, y))
            for key in keys:
                for i, (box, _) in enumerate(d.candidates(lab, stats, labels[key])):
                    a, b, c, e, _ = box
                    xx, yy = x + (a - sx) * 2, y + (b - sy) * 2
                    assert (
                        x < xx < xx + c * 2 < x + w * 2
                        and y < yy < yy + e * 2 < y + h * 2
                    )
                    draw.rectangle(
                        (xx - 7, yy - 7, xx + c * 2 + 6, yy + e * 2 + 6),
                        outline=warn if i else good,
                        width=4,
                    )
            x += w * 2 + 26

    label(50, 24, "BERNAYS    /    1929–30    /    REPEATED OUTLINES", 18, good, True)
    label(48, 60, "A repeated shape can be the wrong mark", 42, dark, True)
    label(
        50,
        125,
        "Teal boxes show the largest eligible components. The orange box shows a smaller candidate.",
        23,
    )
    label(50, 185, "89.18     ist, so ist", 25, dark, True)
    label(662, 185, "89.19     ist, so ist", 25, dark, True)
    panel(
        89,
        50,
        234,
        [(782, 2405, 293, 155, d.IST[:2]), (494, 2560, 293, 155, d.IST[2:])],
    )
    label(50, 560, "Both low strokes look like commas.", 21, warn, True)
    label(
        50,
        594,
        "Selecting the upper mark on line 18 removes the separation between the first and second positions.",
        21,
    )
    draw.line((50, 657, 1248, 657), fill="#becbc7", width=2)
    label(50, 688, "108.13    after A and B", 24, dark, True)
    label(662, 688, "108.14    after A and B", 24, dark, True)
    keys = d.a.TARGET
    # The two crops per line are separate windows and share the same scale.
    panel(
        108,
        50,
        738,
        [
            (1132, 1599, 136, 94, keys[:1]),
            (1619, 1608, 144, 94, keys[1:2]),
            (1187, 1708, 136, 94, keys[2:3]),
            (1611, 1723, 144, 94, keys[3:]),
        ],
    )
    label(
        50,
        949,
        "Each target has just one eligible component. Both B outlines have a longer ending.",
        21,
        good,
        True,
    )
    label(
        50,
        991,
        "The four bottom windows omit intervening words. The contrast does not identify a letter by itself.",
        20,
    )
    label(
        50,
        1043,
        "Hs 973:212    •    Binary ink at twice rectified size    •    Standard threshold    •    Approximate word boxes on 108.14",
        17,
    )
    out.save(path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("png", type=Path)
    render(ap.parse_args().png)
