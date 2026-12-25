"""Private evidence for a fresh reader. Group isolated ink before reading the proof."""

import argparse
import json
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "advice/adviser/32-avoidance"))
from inventory import from_original, manifest

SIGNS = {
    "99.17": (99, 690, 1971, 880, 2107),
    "99.21": (99, 1619, 2417, 1808, 2532),
    "99.07": (99, 746, 701, 949, 831),
    "98.13": (98, 945, 1711, 1131, 1831),
    "100.11": (100, 1543, 1514, 1740, 1638),
    "100.12a": (100, 629, 1685, 814, 1806),
    "100.12b": (100, 1728, 1654, 1920, 1770),
    "100.15": (100, 731, 1922, 916, 2038),
    "98.07": (98, 1064, 974, 1267, 1097),
    "82.06": (82, 1464, 682, 1657, 797),
    "99.12": (99, 1426, 1386, 1538, 1540),
    "99.03": (99, 450, 245, 555, 409),
    "99.18": (99, 1087, 2102, 1203, 2284),
    "43.20": (43, 1717, 2355, 1838, 2510),
    "99.17b": (99, 550, 1946, 741, 2092),
}
LINES = {
    "99.17": (99, 202, 1922, 1948, 2107),
    "99.18": (99, 300, 2092, 1959, 2289),
    "99.21": (99, 256, 2397, 1920, 2553),
}


def packet(dest, seed, images):
    if dest.resolve().is_relative_to(ROOT):
        raise ValueError("use a private directory")
    dest.mkdir(parents=True, mode=0o700, exist_ok=False)
    first, second = dest / "signs", dest / "lines"
    first.mkdir()
    second.mkdir()
    key = {}
    rng = random.Random(seed)
    signs = list(SIGNS)
    rng.shuffle(signs)
    sheet = Image.new("RGB", (5 * 252, 3 * 235), "white")
    d = ImageDraw.Draw(sheet)
    for i, k in enumerate(signs):
        tag = f"S{i + 1:02d}"
        key[tag] = k
        p, *b = SIGNS[k]
        im = images[p].crop(b)
        x, y = i % 5 * 252, i // 5 * 235
        d.text((x + 4, y + 2), tag, fill="black", font_size=21)
        sheet.paste(im, (x + (252 - im.width) // 2, y + 224 - im.height))
    sheet.save(first / "sheet.png")
    (first / "prompt.txt").write_text(
        "Group signs you believe to be the same word and distinguish near matches. Explain a stroke. Then attempt readings, preserving alternatives. Small pieces of the neighbours may be present.\n"
    )
    lines = list(LINES)
    rng.shuffle(lines)
    for i, k in enumerate(lines):
        tag = f"R{i + 1}"
        key[tag] = k
        p, *b = LINES[k]
        images[p].crop(b).save(second / (tag + ".png"))
    (second / "prompt.txt").write_text(
        "First read all the numerals and letters exactly as written. Indicate where the groups come from the earlier sheet. Try the German and put the rows in order. Separate what is written from any proposed corrections.\n"
    )
    (dest / "key.json").write_text(json.dumps(key, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("--seed", type=int, required=True)
    opt = p.parse_args()
    pages = {v[0] for v in SIGNS.values()}
    packet(
        opt.out,
        opt.seed,
        {
            r["page"]: Image.fromarray(from_original(r))
            for r in manifest()
            if r["page"] in pages
        },
    )
