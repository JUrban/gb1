"""One private page and a coordinate map for a layout reader, without any text from a recogniser."""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from layout import geometry, presentation, read, rect, valid

NAVY = "#153450"
RED = "#a42e12"
PAPER = "#faf8f3"
INSTRUCTIONS = """Inspect the uncut page before checking the layout map. Make no transcription yet.
Both views show the same page. Treat a physical stroke as one item however many strips show it.
Use full page pixel coordinates, zero at the original upper left, x to the right, y down.

1. Mark the beginning and end of each reading unit. Include the far end of headings,
   side notes, items over or under a line, formula groups, braces and the margins.
2. Identify cancellations separately. Follow any line to a proposed replacement.
   Locate the attachment point of an insertion. Preserve alternatives if unclear.
3. Consult map.jpg. The numbers in the margins are the original row IDs at their
   approximate heights. Red ink reappears in full in another padded row crop.
   Red does not mean deletion. Blue ink is other substantial assigned ink. Grey marks
   may still matter. The colours and row assignments are fallible suggestions.
4. Save the proposed reading order as a list of units including their row IDs,
   bounding boxes [left,top,right,bottom], roles and uncertainties. A unit may cross
   rows. Split an original row if necessary. Group any two drafts of the same item.
   Keep the surviving reading separate from cancellations, uncertain items and
   material for which you cannot assign an owner. Check for any region used twice.
   Do not guess missing writing. Keep this map fixed for the later reading stage.
"""


def spaced(ys, h, gap=32):
    gap = min(gap, h // (len(ys) + 1))
    out = []
    for i, y in enumerate(ys):
        low = gap if not out else out[-1] + gap
        high = h - gap * (len(ys) - i)
        out.append(min(high, max(low, int(y))))
    return out


def draw_map(seg, rows, view):
    h, w = seg["lab"].shape
    big = np.zeros((len(seg["stats"]), 3), dtype="uint8")
    big[:] = [139, 146, 153]
    big[0] = [255, 255, 255]
    for c, seen in view.items():
        big[c] = [185, 55, 18] if len(seen) > 1 else [18, 60, 99]
    pad = 112
    im = Image.new("RGB", (w + 2 * pad, h + 2 * pad + 12), PAPER)
    im.paste(Image.fromarray(big[seg["lab"]]), (pad, pad))
    dr = ImageDraw.Draw(im)

    def label(x, y, t, col=NAVY, sz=22):
        dr.text((x, y), t, fill=col, anchor="mm", font=ImageFont.load_default(size=sz))

    label(pad + 235, 32, "Ink shown in several strips", RED, 28)
    label(pad + 645, 32, "Other assigned ink", NAVY, 28)
    label(pad + w - 240, 32, "Whole-page coordinates in px", NAVY, 24)
    for x in range(0, w, 200):
        label(pad + x, pad - 25, str(x))
        label(pad + x, pad + h + 27, str(x))
        for y in [pad - 10, pad + h]:
            dr.line((pad + x, y, pad + x, y + 10), fill=NAVY, width=2)
    for y in range(0, h, 100):
        label(pad + w + 52, pad + y, str(y))
        dr.line((pad + w, pad + y, pad + w + 12, pad + y), fill=NAVY, width=2)
    label(45, pad - 26, "Row", NAVY, 21)
    yc = [int(r.yc) for r in rows.values()]
    for i, y, yy in zip(rows, yc, spaced(yc, h), strict=True):
        label(40, pad + yy, f"{i:02d}", NAVY, 24)
        dr.line((66, pad + yy, pad - 6, pad + y), fill=NAVY, width=2)
    return im


def make(source, out, check=None):
    rgb, seg, rows = read(source)
    if check and not valid(rows, json.loads(check.read_text())):
        raise ValueError("geometry differs from supplied line file")
    size = rgb.shape[1::-1]
    scale = float(seg["scale"])
    st = seg["stats"]
    own, vis, *_ = presentation(rows, st, scale, size)
    summary = geometry(rows, st, scale, size)
    out.mkdir(exist_ok=False, parents=True)
    (out / "instructions.txt").write_text(INSTRUCTIONS, encoding="utf-8")
    Image.fromarray(rgb).save(out / "original.png")
    draw_map(seg, rows, vis).save(out / "map.jpg", quality=95, subsampling=0)
    # The ink locations are in the original coordinates, with no margin added.
    layout = {
        "page_size": size,
        "scale": scale,
        "rows": {i: rect(l) for i, l in rows.items()},
        "pairs": summary["pairs"],
        "repeated_components": [
            {
                "id": int(c),
                "xywh": st[c, :4].tolist(),
                "assigned": own[c],
                "visible": sorted(g),
            }
            for c, g in vis.items()
            if len(g) > 1
        ],
    }
    (out / "locations.json").write_text(json.dumps(layout))
    print(len(rows), "rows,", len(summary["pairs"]), "overlapping pairs")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("page_image", type=Path, help="one rectified page PNG")
    ap.add_argument("out", type=Path, help="fresh private directory")
    ap.add_argument(
        "--check-line-file", type=Path, help="optional pipeline line rectangle JSON"
    )
    args = ap.parse_args()
    make(args.page_image, args.out, args.check_line_file)
