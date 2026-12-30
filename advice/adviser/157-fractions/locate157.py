"""Apply the previous Hertz detector to indexed sequents with no retuning."""

import json
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "156-arrows"))
import columns156 as c

a = c.a
f = a.ink.f
PAGES = (38, 39, 40)


def masks():
    allowed = f.pages()
    cv2.setNumThreads(1)
    out = {}
    for record in json.loads((f.ROOT / "annotations/pages_manifest.json").read_text()):
        p = record["page"]
        if p in PAGES:
            if record["photo"] != allowed[p] or record["photo"] == allowed[31]:
                raise ValueError("wrong photo")
            out[p] = a.ink.ink_mask(a.ink.darkness(a.ink.from_original(record)))
    return out


def annotations(page):
    return [
        (x, y, row)
        for p, row, x, y in (
            map(int, line.split())
            for line in (HERE / "arrows.tsv").read_text().splitlines()
        )
        if p == page
    ]


def locate(images, verbose=False):
    source = a.masks([31])[31]
    for p in PAGES:
        im = images[p] if p != 40 else images[p][:1300]
        targets = annotations(p)
        for mode in ("fixed", "scaled"):
            peaks = a.search(np.pad(im, ((0, 72), (0, 0))), source, mode)
            hits = c.exclusive(a.associate(c.remove_dividers(im), peaks))
            paired = [z for z, (left, right) in hits.items() if left and right]
            match = c.reader.test.pair(targets, peaks)
            strict = c.reader.test.pair(targets, peaks, 15, 10)
            final = c.reader.test.pair(targets, paired)
            if verbose and mode == "scaled":
                print(
                    p, "missing", [v for i, v in enumerate(targets) if i not in match]
                )
                print(
                    p, "lost to grouping", [targets[i] for i in match if i not in final]
                )
                print(
                    p,
                    "paired extras",
                    [(z.x, z.y) for z in paired if z not in final.values()],
                )
                print(
                    p, "matched", [(targets[i][-1], z.x, z.y) for i, z in match.items()]
                )
            yield (
                mode,
                p,
                Counter(
                    targets=len(targets),
                    peaks=len(peaks),
                    matched=len(match),
                    strict=len(strict),
                    groups=len(paired),
                    kept=len(final),
                ),
            )


if __name__ == "__main__":
    totals = {"fixed": Counter(), "scaled": Counter()}
    for mode, p, stats in locate(masks(), True):
        print(mode, p, dict(stats))
        totals[mode].update(stats)
    for k, v in totals.items():
        print(k, "all", dict(v))
