"""Private reader material, sampled from the original photos. Never put keys in the reader folder."""

import argparse
import json
import random
from pathlib import Path

from PIL import Image, ImageDraw

from inventory import ROOT, from_original, manifest

# First pass on individual signs. Include extra controls, matched pairs and neighbours.
BOXES = {
    "32.28": (32, 306, 2615, 478, 2729),
    "33.14": (33, 115, 1223, 317, 1350),
    "58.18": (58, 70, 1863, 224, 1953),
    "32.16": (32, 606, 1623, 688, 1717),
    "41.14": (41, 333, 1614, 405, 1732),
    "37.18": (37, 849, 1788, 1101, 1920),
    "32.02": (32, 257, 253, 493, 412),
    "41.23": (41, 91, 2570, 304, 2750),
    "32.20": (32, 221, 1905, 393, 2067),
    "32.21": (32, 939, 1965, 1156, 2110),
    "33.29": (33, 321, 2391, 470, 2543),
    "37.22": (37, 1695, 2335, 1850, 2510),
}
CONTEXT = {
    "32.28": (32, 183, 2568, 1842, 2798),
    "33.14": (33, 84, 1161, 734, 1381),
    "58.18": (58, 0, 1583, 530, 2155),
    "37.18": (37, 512, 1773, 1762, 1948),
    "32.16": (32, 242, 1573, 862, 1732),
}


def generate(images, folder, seed):
    if folder.resolve().is_relative_to(ROOT):
        raise ValueError("keep the derived images outside the repo")
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    first, second = folder / "first", folder / "second"
    first.mkdir()
    second.mkdir()
    rng = random.Random(seed)
    codes = list(BOXES)
    rng.shuffle(codes)
    sheet = Image.new("RGB", (3 * 400, 4 * 250), "white")
    d = ImageDraw.Draw(sheet)
    key = {}
    for i, k in enumerate(codes):
        tag = f"Q{i + 1}"
        key[tag] = k
        p, *b = BOXES[k]
        im = images[p].crop(b)
        w, h = im.size
        patch = im.resize((round(1.34 * w), round(1.34 * h)), Image.Resampling.LANCZOS)
        x, y = i % 3 * 400, i // 3 * 250
        d.text((x + 4, y + 2), tag, fill="black", font_size=21)
        sheet.paste(patch, (x + (400 - patch.width) // 2, y + 250 - patch.height - 4))
    sheet.save(first / "signs.png")
    (first / "read.txt").write_text(
        "Group signs that appear to represent the same German word. Which other group, if any, shares a stem with each? Mention one distinguishing stroke. Only then give any proposed readings, preserving alternatives. Some edges include neighbours.\n"
    )
    contexts = list(CONTEXT)
    rng.shuffle(contexts)
    for i, k in enumerate(contexts):
        tag = f"V{i + 1}"
        key[tag] = k
        p, *b = CONTEXT[k]
        images[p].crop(b).save(second / f"{tag}.png")
    (second / "read.txt").write_text(
        "Read the German shorthand in each fragment. Respect separate columns. Report any changed assessment of a first-pass sign and why.\n"
    )
    (folder / "key.json").write_text(json.dumps(key, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--seed", type=int, required=True)
    opt = p.parse_args()
    pages = {v[0] for v in BOXES.values()}
    generate(
        {
            r["page"]: Image.fromarray(from_original(r))
            for r in manifest()
            if r["page"] in pages
        },
        opt.folder,
        opt.seed,
    )
