"""Extract word-free signs from the original 1929/30 development sheets only."""

import json
import sys
from collections import Counter
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

from ink54 import describe

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "44-local-qwen"))
import h19_packet as ac
import h20_packet as b
from h19_gallery import FONT, headings
from h19_packet import SHEETS, digest, git, require


def target(image):
    raw = np.asarray(image)
    require(image.mode == "L" and image.height == 346, "target panel")
    row = np.flatnonzero(raw[37] < 255)
    require(len(row) > 8 and row[0] == 26 and row[-1] == 25 + len(row), "frame extent")
    end = int(row[-1]) - 3
    require(
        (end - 30) % 3 == 0
        and np.all(raw[37:39, 26 : end + 4] == 0)
        and np.all(raw[329:331, 26 : end + 4] == 0),
        "frame geometry",
    )
    return image.crop((30, 40, end, 328))


def starts(band, word):
    """Find exact x origins by repeated caption raster and demand a complete match."""
    face = ImageFont.truetype(FONT, 18)

    def draw(x):
        panel = Image.new("L", band.size, 255)
        ImageDraw.Draw(panel).text((x, 0), word, fill=0, font=face)
        return panel

    stamp = draw(0)
    first = ImageOps.invert(stamp).getbbox()[0]
    left = np.asarray(band).copy()
    origins = []
    while left.min() < 255:
        x = int(np.flatnonzero(left.min(axis=0) < 255)[0]) - first
        require(
            x == 20 if not origins else x >= origins[-1] + 12 * len(word) + 40,
            "caption separation",
        )
        ink = np.asarray(draw(x))
        used = ink < 255
        require(
            used.any() and len(origins) < 3 and np.array_equal(left[used], ink[used]),
            "unexpected exact-word caption",
        )
        left[used] = 255
        origins.append(x)
    return origins


def extract(panel, words):
    h = panel.height
    w = panel.width
    kinds = [kind for kind, *_ in headings(panel, words)]
    # 12 top margin, two headers and the lower margin. An empty row uses height 10.
    block = [34 + (10 if k == "absent" else 211) + 28 for k in kinds]
    require(h == 12 + sum(block) + 20, "wrong sheet height")
    sides = []
    for kind, y, word in zip(kinds, [46, 46 + block[0]], words, strict=True):
        cells = []
        if kind == "exact":
            origin = starts(panel.crop((0, y + 213, w, y + 239)), word)
            row = panel.crop((0, y, w, y + 211))
            require(
                bool(origin) == (np.asarray(row).min() < 255), "orphan ink or caption"
            )
            for x, u in zip(
                origin, origin[1:] + [w + 30] if origin else [], strict=True
            ):
                end = u - 40
                require(
                    end > x and np.all(np.asarray(row)[:, end : min(u, w)] == 255),
                    "missing separator",
                )
                cells.append(row.crop((x, 0, end, 211)))
        sides.append(cells)
    return kinds, sides


def load(*, visit=None):
    require(
        ac.REV.startswith("d0217f2") and b.REV.startswith("326f182"),
        "unexpected packet revisions",
    )
    records = {}
    hashes = {}
    for source in (ac, b):
        entries = source.resources()
        manifest = json.loads(git("show", source.REV + ":" + SHEETS + "/MANIFEST.json"))
        for group in {k.split("/")[0] for k in entries}:
            require(group in ("set_a", "set_b", "set_c"), "scope")
            for field in ("gallery_pages", "target_pages"):
                require(
                    not set(manifest[group][field])
                    & {25, 45, 64, 85, 91, 113, 30, 53, 89, 118},
                    "page exclusion",
                )
        for path, words in entries.items():
            require(path not in records, "duplicate")

            def picture(folder, path=path, source=source):
                key = path.replace("/items/", "/" + folder + "/")
                raw = git("show", source.REV + ":" + SHEETS + "/" + key)
                hashes[key] = digest(raw)
                with Image.open(BytesIO(raw)) as image:
                    return image.copy()

            query = target(picture("target"))
            kinds, sides = extract(picture("gallery"), words)
            if visit is not None:
                visit(path, query, sides)
            records[path] = (
                kinds,
                describe(query),
                [list(map(describe, side)) for side in sides],
            )
    require(len(records) == 213 and len(hashes) == 426, "incomplete")
    return records, digest(json.dumps(hashes, sort_keys=True).encode())


if __name__ == "__main__":
    data, signature = load()
    print(signature)
    print(
        Counter(
            (k, len(s))
            for kinds, _, sides in data.values()
            for k, s in zip(kinds, sides, strict=True)
        )
    )
