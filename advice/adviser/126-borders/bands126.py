"""Local H100 photo inspection. Retain only coordinates and fingerprints."""

import argparse
import csv
import hashlib
import json
import re
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import cv2
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
H100 = ROOT / "annotations/ms1927/arbiter_ink_h100"
sys.path[:0] = [
    str(ROOT / "src"),
    str(ROOT / "scripts"),
    str(HERE.parent / "106-transfer"),
    str(ROOT / "scripts/ms1927"),
]
import edge_audit
import lines
import marks
import pages
import pool106


def eligible(page, leaf):
    return page not in marks.HELD and pool106.photo(leaf) not in pool106.SKIP


def locations():
    with (H100 / "places.tsv").open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            page = int(row["page"])
            leaf = row["photo side"]
            if eligible(page, leaf) and (
                row["kind"].startswith("asked:") or row["kind"] == "control, ends"
            ):
                n = int(row["number"])
                if n == 2:
                    # +l28 is an insertion from 55 into 50 (notebook, batch 1).
                    if (page, leaf, row["row"]) != (50, "IMG_1115_L", "28"):
                        raise ValueError("check moved control")
                    leaf = "IMG_1117_R"
                    if not eligible(55, leaf):
                        raise ValueError("skip moved control")
                yield n, page, leaf, int(row["row"])


M = 130


def bounds():
    # Read only supplied frame numbers, dropping the padding.
    rx = (
        r"row l(\d+); pictures: place(\d+).*?x (\d+) to (\d+);.*?about y (\d+) to (\d+)"
    )
    return {
        int(n): (int(row), *(int(v) - M for v in (l, h, a, b)))
        for f in H100.glob("opus_?/pages.md")
        for row, n, l, h, a, b in re.findall(rx, f.read_text())
    }


def camera(leaf):
    stem = pool106.photo(leaf)
    if stem in pool106.SKIP or leaf not in {k[2] for k in locations()}:
        raise ValueError("unlisted photo")
    path = ROOT / f"photos/PB-Vorl1927/{stem}.jpeg"
    with tempfile.TemporaryDirectory() as tmp:
        (rec,) = [
            o
            for o in pages.extract(path, tmp, single=leaf[-1] == "S")
            if o.side == leaf[-1]
        ]
        rgb = pages.load_rgb(rec.out)
        wide, _, _ = edge_audit.extended(
            pages.load_rgb(path), {"quad": rec.quad, "crop": (rec.x0, rec.x1)}, M
        )
        wide[M:-M, M:-M] = rgb
    return rgb, Image.fromarray(wide)


def records(out):
    cv2.setNumThreads(1)
    anchor = bounds()
    batches = defaultdict(list)
    for n, p, leaf, row in locations():
        batches[p, leaf].append((n, row))
    for (p, leaf), rows in batches.items():
        rgb, page = camera(leaf)
        seg = lines.segment_page(rgb)
        for n, row in rows:
            line = seg["lines"][row]
            hint, x0, x1, a, b = anchor[n]
            if (hint, a, b) != (row, line.y0, line.y1):
                raise ValueError(
                    f"check frame {n}: {hint, a, b} vs {row, line.y0, line.y1}"
                )
            y0 = int(line.y0) - 100
            y1 = int(line.y1) + 100
            strip, _ = lines.line_image(seg, line)
            if strip is None:
                raise ValueError("empty strip")
            band = page.crop((0, y0 + M, page.width, y1 + M))
            if out is not None:
                band.save(out / f"{n:02}-band.png")
                Image.fromarray(strip).save(out / f"{n:02}-strip.png")
            yield {
                "n": n,
                "page": p,
                "leaf": leaf,
                "row": row,
                "width": page.width - 2 * M,
                "focus": [x0, x1],
                "band": [y0, y1],
                "box": [int(x) for x in (line.x0, line.y0, line.x1, line.y1)],
                "pixels": hashlib.sha256(band.tobytes() + strip.tobytes()).hexdigest(),
            }


def build(out=None):
    if out is not None:
        if out.resolve().is_relative_to(ROOT):
            raise ValueError("keep photographs outside Git")
        out.mkdir(parents=True, exist_ok=True)
    return list(records(out))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path)
    print(json.dumps(build(ap.parse_args().out), indent=2, sort_keys=True))
