"""Private comparison for the missing words on 59. Keep the key away from readers."""

import argparse
import json
import random
from pathlib import Path

from PIL import Image, ImageDraw

from inventory import ROOT, from_original, manifest

# Page and original rectified coordinates, no transcriptions in the sheet.
PARTS = {
    "59.04a": (59, 1251, 393, 1380, 569),
    "59.04b": (59, 1380, 447, 1466, 565),
    "17.13": (17, 650, 1768, 778, 1962),
    "30.06": (30, 395, 907, 542, 1140),
    "53.04": (53, 1140, 343, 1311, 453),
    "01.13": (1, 1232, 2126, 1405, 2276),
    "03.17": (3, 471, 2462, 646, 2609),
    "07.11": (7, 811, 1685, 900, 1809),
    "32.02": (32, 1658, 300, 1752, 415),
    "03.15": (3, 1627, 2188, 1727, 2306),
    "70.09": (70, 438, 1295, 532, 1419),
    "01.05": (1, 454, 684, 574, 813),
    "08.26": (8, 813, 2696, 914, 2798),
    "59.04c": (59, 1474, 438, 1641, 558),
    "32.28": (32, 306, 2615, 478, 2729),
    "58.18": (58, 70, 1863, 224, 1953),
}


def draw(out, seed, images):
    if out.resolve().is_relative_to(ROOT):
        raise ValueError("use a private directory outside the repo")
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    first, second, third = [out / p for p in ("signs", "line", "link")]
    for d in first, second, third:
        d.mkdir()
    order = list(PARTS)
    random.Random(seed).shuffle(order)
    sheet = Image.new("RGB", (4 * 280, 4 * 290), "white")
    pen = ImageDraw.Draw(sheet)
    key = {}
    for i, k in enumerate(order):
        label = f"U{i + 1:02d}"
        key[label] = k
        p, *box = PARTS[k]
        im = images[p].crop(box)
        x, y = i % 4 * 280, i // 4 * 290
        pen.text((x + 4, y + 2), label, fill="black", font_size=21)
        sheet.paste(im, (x + (280 - im.width) // 2, y + 285 - im.height))
    sheet.save(first / "signs.png")
    (first / "read.txt").write_text(
        "Group signs with the same reading. Identify any pair where just a part recurs, saying which part. Distinguish similar small signs. Then suggest any German readings. State doubts.\n"
    )
    images[59].crop((327, 347, 2011, 610)).save(second / "heading.png")
    (second / "read.txt").write_text(
        "Read the entire line of shorthand. Which earlier groups apply to each sign after the first stop? Record the answer before looking at anything else.\n"
    )
    images[58].crop((0, 1570, 543, 2160)).save(third / "left.png")
    images[59].crop((0, 0, 2019, 796)).save(third / "right.png")
    (third / "read.txt").write_text(
        "These are a margin and the top of the following page. Explain any relation between them. Give your best readings of the note, including small marks, and any revision to your last answer.\n"
    )
    (out / "key.json").write_text(json.dumps(key, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    opt = parser.parse_args()
    pages = {v[0] for v in PARTS.values()}
    draw(
        opt.out,
        opt.seed,
        {
            r["page"]: Image.fromarray(from_original(r))
            for r in manifest()
            if r["page"] in pages
        },
    )
