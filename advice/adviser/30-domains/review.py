"""Rebuild private comparison sheets from non-test 1929/30 originals. No local reference needed."""

import argparse
import json
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "advice/adviser/14-reread"))
from geometry import from_original

# A little context on both sides, including elevated signs. The bounds are on the full crop.
ROWS = {
    "82.06": (82, 1155, 643, 1705, 828),
    "82.09": (82, 235, 937, 1021, 1098),
    "82.11": (82, 255, 1209, 1070, 1371),
    "82.19": (82, 111, 2188, 635, 2375),
    "84.04": (84, 1507, 388, 1937, 564),
    "84.07": (84, 247, 806, 752, 982),
    "84.20": (84, 236, 2644, 758, 2800),
    "101.09": (101, 1328, 1274, 1842, 1447),
    "101.12": (101, 210, 1710, 812, 1914),
}

# The overwritten predicates are mixed with clean ones on the same page.
LETTERS = {
    "10.1": (101, 480, 1456, 595, 1569),
    "10.2": (101, 824, 1440, 940, 1568),
    "10.3": (101, 1200, 1454, 1321, 1578),
    "10.4": (101, 1552, 1454, 1674, 1578),
    "11.1": (101, 466, 1600, 575, 1720),
    "11.2": (101, 833, 1598, 942, 1720),
    "11.3": (101, 1195, 1600, 1331, 1720),
    "11.4": (101, 1555, 1600, 1667, 1720),
}


def make(dest, seed):
    if dest.resolve().is_relative_to(ROOT):
        raise ValueError("keep the sheets private and outside the repo")
    reserved = set(
        json.loads((ROOT / "config/folds.json").read_text())["test_pages_excluded"]
    )
    needed = {b[0] for b in list(ROWS.values()) + list(LETTERS.values())}
    if reserved & needed:
        raise ValueError("test page")
    dest.mkdir(mode=0o700, parents=True, exist_ok=False)
    r = dest / "reader"
    r.mkdir()
    manifest = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    pages = {
        p["page"]: Image.fromarray(from_original(p))
        for p in manifest
        if p["page"] in needed
    }
    key = {}
    rnd = random.Random(seed)
    for code, bank, n, w, h, z in [
        ("R", ROWS, 1, 920, 220, 1),
        ("P", LETTERS, 4, 320, 330, 2),
    ]:
        sheet = Image.new("RGB", (n * w, ((len(bank) + n - 1) // n) * h), "white")
        draw = ImageDraw.Draw(sheet)
        pool = list(bank)
        rnd.shuffle(pool)
        for i, k in enumerate(pool):
            tag = code + str(i + 1)
            key[tag] = k
            p, x, y, u, v = bank[k]
            if not (0 <= x < u <= pages[p].width and 0 <= y < v <= pages[p].height):
                raise ValueError(k)
            patch = pages[p].crop((x, y, u, v))
            if z != 1:
                patch = patch.resize(
                    (patch.width * z, patch.height * z), Image.Resampling.LANCZOS
                )
            a, b = (i % n) * w, (i // n) * h
            draw.text((a + 5, b + 5), tag, fill="black", font_size=21)
            sheet.paste(patch, (a + w - patch.width - 12, b + h - patch.height - 6))
        sheet.save(r / (code + ".png"))
    (r / "task.txt").write_text(
        "P. Group the clean capitals. For each overwritten character, identify any plausible layers and their distinguishing strokes. State separately whether you can tell their order. R. Match recurring signs. Include any very small marks above the writing. State which ones look like words, punctuation or stray ink. Give groups before suggesting names. Some borders contain part of another line.\n"
    )
    (dest / "key.json").write_text(json.dumps(key, indent=2))
    for p, region in [
        (82, (144, 615, 1905, 1375)),
        (84, (96, 1709, 1973, 1995)),
        (101, (103, 1244, 1959, 1922)),
    ]:
        pages[p].crop(region).save(dest / f"{p}.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    opt = parser.parse_args()
    make(opt.out, opt.seed)
