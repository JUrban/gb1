"""Produce a private packet of whole-row photographs with no text, locations or labels."""
from argparse import ArgumentParser
import base64
from concurrent.futures import ProcessPoolExecutor
import io
import os
from pathlib import Path
import sys

from PIL import Image, ImageDraw

import inventory129 as inv

sys.path.insert(0, str(inv.HERE.parent / "92-qwen-endings"))
from read92 import check, lock, ROOT


def band(rgb, line):
    h, w = rgb.shape[:2]
    a, b = int(line.y0), int(line.y1)
    check(0 <= a < b <= h)
    top, bottom = max(0, a - 55), min(h, b + 55)
    im = Image.new("RGB", (w + 64, bottom - top), "white")
    im.paste(Image.fromarray(rgb[top:bottom]), (32, 0))
    draw = ImageDraw.Draw(im)
    for x in (4, w + 35):
        draw.rectangle((x, a - top, x + 24, b - top - 1), fill="#c22633")
    stream = io.BytesIO()
    im.save(stream, format="PNG")
    return base64.b64encode(stream.getvalue()).decode("ascii")


def render(task):
    name, count, ids = task
    inv.b.cv2.setNumThreads(1)
    rgb = inv.pool.camera(name)
    lines = inv.b.lines.segment_page(rgb)["lines"]
    check(len(lines) == count and all(0 <= i < count for i in ids))
    return [band(rgb, lines[i]) for i in ids]


def packet():
    coords = list(inv.cases())
    keys = [k for k, _ in coords]
    check(len(keys) == len(set(keys)) == 75 and keys == sorted(keys))
    pages = sorted({n for n, _ in keys})
    check(len(pages) == 20 and len({inv.pool.photo(n) for n in pages}) == 16)
    sizes = {e["name"]: e["rows"] for e, _ in inv.pool.folders(inv.pool.FIRST)
             if e["name"] in pages}
    tasks = [(n, sizes[n], [i for name, i in keys if name == n]) for n in pages]
    with ProcessPoolExecutor(5) as pool:
        photos = [x for batch in pool.map(render, tasks) for x in batch]
    check(len(photos) == len(set(photos)) == 75)
    return dict(cards=photos)


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    opt = cli.parse_args()
    dest = opt.dest.resolve()
    check(not dest.is_relative_to(ROOT))
    print("Packet", lock(dest / "packet.json", packet(), True))
