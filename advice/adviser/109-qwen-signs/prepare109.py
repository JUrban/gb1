"""Build the private packet from photo coordinates alone. No typed formula or class lookup."""
from argparse import ArgumentParser
import base64
import collections
import itertools
import os
from pathlib import Path
import re
import sys

import cv2
import numpy as np

from read109 import HERE, ROOT, check, digest, lock

sys.path.insert(0, str(HERE.parent / "106-transfer"))
import pool106 as pool  # noqa: E402


def coordinates(raw):
    result = []
    for line in raw.splitlines():
        name, row, ch, *points = line.split()
        check(pool.photo(name) not in pool.SKIP and row.isdecimal())
        check(re.fullmatch("[a-z]", ch) and points)
        last = -1
        for p in points:
            x, y = map(int, p.split(","))
            check(last < x and y >= 0)
            last = x
            result.append((name, int(row), ch, (x, y)))
    return result


def crop(rgb, x, y):
    h, w, channels = rgb.shape
    check(0 <= x < w and 0 <= y < h and channels == 3)
    # Replicate a rim only when the patch reaches the edge of the rectified page.
    rows = np.clip(np.arange(y - 72, y + 72), 0, h - 1)
    cols = np.clip(np.arange(x - 96, x + 96), 0, w - 1)
    return rgb[np.ix_(rows, cols)]


def controls():
    return itertools.product("xanu", (False, True), (False, True))


def printed(ch, left, right):
    image = np.full((144, 192, 3), 250, np.uint8)
    for symbol, center in ((ch, 96), ("(" if left else "", 53), (")" if right else "", 139)):
        if symbol:
            face = cv2.FONT_HERSHEY_SIMPLEX
            (width, _), _ = cv2.getTextSize(symbol, face, 1.65, 3)
            cv2.putText(image, symbol, (center - width // 2, 84), face, 1.65,
                        (20, 20, 20), 3, cv2.LINE_AA)
    return image


def pack(ch, rgb):
    check(rgb.shape == (144, 192, 3) and rgb.dtype == np.uint8)
    ok, raw = cv2.imencode(".png", cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
    check(ok)
    return dict(letter=ch, png=base64.b64encode(raw).decode("ascii"))


def prepare():
    cv2.setNumThreads(1)
    raw = (pool.HERE / "centres.txt").read_bytes()
    locations = coordinates(raw.decode("utf-8"))
    pages = collections.defaultdict(list)
    for i, (name, _, ch, xy) in enumerate(locations):
        pages[name].append((i, ch, xy))
    check(len(locations) == 85 and len(pages) == 13 and len({pool.photo(p) for p in pages}) == 11)
    cards = [None] * 85
    for name, items in pages.items():
        rgb = pool.camera(name)
        for i, ch, xy in items:
            cards[i] = pack(ch, crop(rgb, *xy))
    cards.extend(pack(ch, printed(ch, left, right)) for ch, left, right in controls())
    check(len({c["png"] for c in cards}) == len(cards) == 101)
    return dict(centres=digest(raw), cards=cards)


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    opt = cli.parse_args()
    dest = opt.dest.resolve()
    check(not dest.is_relative_to(ROOT))
    print("Packet", lock(dest / "packet.json", prepare(), True))
