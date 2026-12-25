"""Build separate stages for private, blinded longhand inspection."""

import argparse
import json
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "advice/adviser/32-avoidance"))
from inventory import from_original, manifest

LETTERS = {
    "07": (1288, 805, 1387, 906),
    "08p": (1499, 916, 1587, 1021),
    "08a": (411, 943, 485, 1024),
    "12a": (730, 1296, 818, 1370),
    "12b": (901, 1272, 1004, 1366),
    "13b": (484, 1406, 580, 1501),
    "13a": (966, 1449, 1047, 1521),
    "13b2": (1149, 1430, 1244, 1523),
    "13b3": (1792, 1437, 1868, 1518),
}
PARTS = {
    "106.12r": (106, 1365, 1532, 1952, 1700),
    "106.12l": (106, 634, 1535, 1116, 1692),
    "106.10": (106, 1241, 1352, 1831, 1459),
    "107.03": (107, 491, 230, 1359, 373),
    "107.04": (107, 485, 366, 801, 527),
}
PASSAGES = {"106": (106, 28, 838, 1960, 1734), "107": (107, 67, 0, 1931, 1565)}


def packet(dest, seed, images):
    if dest.resolve().is_relative_to(ROOT):
        raise ValueError("use a private directory")
    dest.mkdir(mode=0o700, parents=True, exist_ok=False)
    first, second, third = [dest / p for p in ("isolated", "expressions", "passages")]
    for d in (first, second, third):
        d.mkdir()
    key = {}
    rng = random.Random(seed)
    codes = list(LETTERS)
    rng.shuffle(codes)
    sheet = Image.new("RGB", (3 * 260, 3 * 254), "white")
    pen = ImageDraw.Draw(sheet)
    for i, k in enumerate(codes):
        tag = f"L{i + 1}"
        key[tag] = k
        im = images[107].crop(LETTERS[k])
        im = im.resize((im.width * 2, im.height * 2), Image.Resampling.LANCZOS)
        x, y = i % 3 * 260, i // 3 * 254
        pen.text((x + 3, y + 1), tag, fill="black", font_size=21)
        sheet.paste(im, (x + (260 - im.width) // 2, y + 248 - im.height))
    sheet.save(first / "letters.png")
    (first / "prompt.txt").write_text(
        "Group and read these handwritten letters, then flag alterations. If altered, distinguish the likely final letter from earlier strokes. Preserve any doubts.\n"
    )
    for d, table, prefix in [(second, PARTS, "T"), (third, PASSAGES, "P")]:
        order = list(table)
        rng.shuffle(order)
        for i, k in enumerate(order):
            tag = f"{prefix}{i + 1}"
            key[tag] = k
            p, *b = table[k]
            images[p].crop(b).save(d / f"{tag}.png")
    (second / "prompt.txt").write_text(
        "Read each mathematical expression literally. Count letters and parentheses, including nested groups. Give any alternatives.\n"
    )
    (third / "prompt.txt").write_text(
        "Put the pages in order. Reconsider the earlier letter and formula readings. Separate any changes based on pen strokes from ones based on the argument.\n"
    )
    (dest / "key.json").write_text(json.dumps(key, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("--seed", type=int, required=True)
    opt = p.parse_args()
    packet(
        opt.out,
        opt.seed,
        {
            r["page"]: Image.fromarray(from_original(r))
            for r in manifest()
            if r["page"] in (106, 107)
        },
    )
