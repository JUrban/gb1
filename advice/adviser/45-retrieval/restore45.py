"""Build a local comparison gallery from public page images and word rectangles."""

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE.parent / n) for n in ["14-reread", "44-local-qwen"]] + [
    str(ROOT / "scripts"),
    str(ROOT / "src"),
]
import gallery_match as gm
from edition.lexicon import page_bbox
from geometry import from_original, segment_page
from lines import line_image
from look_again import gallery_choice

EXPECTED = {25, 30, 45, 53, 64, 85, 89, 91, 113, 118}


def inventory():
    if gm.BANNED != EXPECTED:
        raise ValueError("pilot exclusions changed")
    with (ROOT / "transcription/occurrences.tsv").open(encoding="utf8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            page = int(r["page"])
            if page in EXPECTED or r["alignment"] != "hand":
                continue
            name = r["crop"] + ".png"
            if gm.page(name) != page:
                raise ValueError("mismatched row")
            yield {
                "page": page,
                "line": int(r["line"]),
                "k": int(r["word"]),
                "name": name,
                "tok": r["written"],
                "logp_char": float(r["logp"]),
                "box": tuple(map(int, r["bbox"].split(","))),
            }


def recover(geom, box, width):
    """Invert the horizontal extrema and require an exact four-coordinate round trip."""
    m = np.linalg.inv(np.vstack([geom["M"], [0, 0, 1]]))
    slope = m[0, 0]
    if slope <= 0:
        raise ValueError("reversed line")
    off = m[0, 0] * geom["c0"] + m[0, 1] * geom["top"] + m[0, 2] + geom["x0"]
    dy = m[0, 1] * 96

    def near(x, offset):
        approx = (x - offset) / slope
        r = int(np.ceil(1 / slope)) + 1
        return range(max(0, round(approx) - r), min(width, round(approx) + r) + 1)

    cand = []
    for i in near(box[0], off + min(dy, 0)):
        for j in near(box[2], off + max(dy, 0)):
            if i < j and page_bbox(geom, i, j) == box:
                cand.append((i, j))
    if len(cand) != 1:
        raise ValueError(f"{len(cand)} exact inverses for {box}")
    return cand[0]


def process(job):
    photo, pin, items, out = job
    p = photo["page"]
    if p in EXPECTED or any(r["page"] != p for r in items):
        raise ValueError("wrong page")
    cv2.setNumThreads(1)
    seg = segment_page(from_original(photo))
    if [[l.x0, l.y0, l.x1, l.y1] for l in seg["lines"]] != pin:
        raise ValueError(f"segmentation drift on {p}")
    lines = {}
    counts = Counter()
    for r in items:
        l = r["line"]
        if l not in lines:
            lines[l] = line_image(seg, seg["lines"][l])
        im, geom = lines[l]
        i, j = recover(geom, r["box"], im.shape[1])
        crop = im[:, i:j]
        if crop.shape[0] != 96 or crop.max() <= 40:
            raise ValueError("empty or wrong crop")
        Image.fromarray(crop).save(out / r["name"])
        counts["verified_boxes"] += 1
    counts["lines"] = len(lines)
    return counts


def build(out, jobs):
    if out.resolve().is_relative_to(ROOT):
        raise ValueError("use a fresh private directory outside the checkout")
    out.mkdir(parents=True, exist_ok=False, mode=0o700)
    bank = gallery_choice(inventory(), gm.BANNED)
    index = {w: [r["name"] for r in records] for w, records in bank.items()}
    bypage = defaultdict(list)
    for records in bank.values():
        for r in records:
            bypage[r["page"]].append(r)
    manifest = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    pins = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    tasks = [
        (m, pins[f"{p:03d}"]["rows"], bypage[p], out)
        for m in manifest
        if (p := m["page"]) in bypage
    ]
    if len(tasks) != len(bypage) or {m["page"] for m, *_ in tasks} != set(bypage):
        raise ValueError("missing or duplicated photograph")
    total = Counter(spellings=len(bank), pages=len(tasks))
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for count in pool.map(process, tasks):
            total.update(count)
    if total["verified_boxes"] != sum(map(len, index.values())):
        raise ValueError("incomplete")
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=0))
    return dict(total)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args()
    print(json.dumps(build(a.out, a.jobs), indent=2))
