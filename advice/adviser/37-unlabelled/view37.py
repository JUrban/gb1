"""Generate private comparison sheets with no proposed readings. No scoring here."""

import argparse
import json
import random

import numpy as np
from PIL import Image, ImageDraw

from pairs import HERE, ROOT, objects, samples

# isort: split

from inventory import from_original, manifest


def panel(images, table, indices, keys, output):
    sheet = Image.new("RGB", (1310, 218 * len(table)), "white")
    pen = ImageDraw.Draw(sheet)
    for i, (tag, pair) in enumerate(table):
        pen.text((1, i * 218 + 1), tag, fill="black", font_size=20)
        for side, (p, r, t) in enumerate(pair):
            sel = keys[indices[p, r][t : t + 4]]
            if len(sel) != 4:
                raise ValueError("missing component")
            x, y = sel[:, 4:6].min(0)
            a, b = sel[:, 6:].max(0)
            im = images[p].crop(tuple(map(int, (x - 15, y - 16, a + 15, b + 16))))
            im.thumbnail((608, 197))
            sheet.paste(
                im, (44 + side * 630 + (630 - im.width) // 2, i * 218 + 210 - im.height)
            )
    sheet.save(output)


def packet(dest, k, seed):
    if dest.resolve().is_relative_to(ROOT):
        raise ValueError("use a private directory")
    dest.mkdir(parents=True, mode=0o700, exist_ok=False)
    read = dest / "reader"
    read.mkdir()
    rankings = json.loads((HERE / "pairs.json").read_text())
    rows = samples()
    rng = random.Random(seed)
    answer = {}
    records = {r["page"]: r for r in manifest()}
    for group, addresses in rows.items():
        table = []
        top = rankings[group]["four"]["top"][:10]
        rng.shuffle(top)
        for j, (p, r, a, q, s, b, _) in enumerate(top):
            tag = group[0].upper() + str(j + 1)
            pair = [(p, r, a), (q, s, b)]
            rng.shuffle(pair)
            answer[tag] = pair
            table.append((tag, pair))
        indices = dict(zip(addresses, objects(k, addresses, 1), strict=True))
        images = {
            p: Image.fromarray(from_original(records[p]))
            for p in sorted({p for tag, pair in table for p, r, t in pair})
        }
        panel(images, table, indices, k, read / (group + ".png"))
        del images
    (read / "read.txt").write_text(
        "Compare each pair. Mark exactly which parts, if any, are likely to agree. "
        "Check for formulas, strokes detached from a word, punctuation, and cancellations. "
        "Then try readings. Preserve uncertainty.\n"
    )
    (dest / "key.json").write_text(json.dumps(answer))


if __name__ == "__main__":
    from pathlib import Path

    p = argparse.ArgumentParser()
    p.add_argument("inventory", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--seed", type=int, required=True)
    opt = p.parse_args()
    with np.load(opt.inventory) as f:
        keys = f["keys"]
    packet(opt.out, keys, opt.seed)
