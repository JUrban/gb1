"""Blind row measurements. Pixels are used locally and never written."""

import argparse
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
from pages import load_rgb, warp
from segment import segment_page, tokenize


def from_original(rec):
    rgb = load_rgb(ROOT / "photos/PB-Lect29-30" / rec["photo"])
    if rec["rotate180"]:
        rgb = np.ascontiguousarray(rgb[::-1, ::-1])
    q = np.asarray(rec["quad"], np.float32)
    # The tracked manifest rounds quad coordinates to 0.1 px. At p.58
    # that changes the rounded width by 1. Reproduce src/pages.py precisely.
    if rec["side"] == "M":
        spec = json.loads((ROOT / "annotations/reshoots.json").read_text())[
            rec["photo"]
        ]
        q = np.array(spec["pages"][str(rec["page"])], np.float32) * (
            rgb.shape[1] / spec["preview_w"]
        )
    raw = warp(rgb, q, rec["size"][1])
    a, b = rec["crop_x"]
    rgb = raw[:, a:b]
    if list(rgb.shape[1::-1]) != rec["size"]:
        raise ValueError(f"wrong shape on {rec['page']}")
    return np.ascontiguousarray(rgb)


def measure(seg):
    scale = seg["scale"]
    st = seg["stats"]
    for line in seg["lines"]:
        cc = st[line.cc]
        # Count separated groups at three horizontal scales. Small isolated
        # pen marks can be dots, commas or other parts of a neighbouring word.
        n = []
        for threshold in (0.18, 0.32, 0.6):
            groups = tokenize(line, st, scale, threshold)
            n.append(sum(t.h > 0.4 * scale or t.w > 0.55 * scale for t in groups))
        yield [int(x) for x in n] + [
            len(line.tokens),
            int((cc[:, 4] > 0.05 * scale**2).sum()),
            round(float(cc[:, 4].sum() / scale**2), 4),
            round((line.x1 - line.x0) / scale, 4),
            round((line.y1 - line.y0) / scale, 4),
            round(float(cc[:, 2].sum() / scale), 4),
        ]


def process(rec):
    cv2.setNumThreads(1)
    seg = segment_page(from_original(rec))
    return str(rec["page"]), list(measure(seg))


def run():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument(
        "--probe",
        action="store_true",
        help="compare segmentation only, without exporting features",
    )
    ap.add_argument(
        "--quick", action="store_true", help="probe just pages 24, 36 and 44"
    )
    opt = ap.parse_args()
    cv2.setNumThreads(1)
    if opt.quick:
        keys = set()
        pages = {24, 36, 44}
    else:
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "13-choices"))
        from compare import folds_data

        keys = {tuple(t["key"]) for _, rows in folds_data() for t, _, _ in rows}
        pages = {p for p, _ in keys}
    manifest = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    with ProcessPoolExecutor(max_workers=opt.jobs) as pool:
        feats = dict(pool.map(process, [r for r in manifest if r["page"] in pages]))
    drift = {}
    for p in sorted(pages):
        with (ROOT / f"edition/pages/p{p:03d}.md").open(encoding="utf-8") as f:
            head = [next(f) for _ in range(10)]
        expected = int(re.search(r"(\d+) segmented lines", "".join(head))[1])
        actual = len(feats[str(p)])
        if actual != expected:
            drift[p] = (expected, actual)
    missing = [(p, i) for p, i in keys if i >= len(feats[str(p)])]
    print(
        "OpenCV",
        cv2.__version__,
        "drift (edition, here)",
        drift,
        "missing",
        sorted(missing),
    )
    if opt.probe or opt.quick:
        return
    if missing or drift:
        raise ValueError("archive mismatch, try the OpenCV build in the report")
    opt.out.write_text(json.dumps(feats))
    print(
        len(pages),
        "pages",
        sum(len(feats[str(p)]) for p in pages),
        "rows",
        len(keys),
        "scored",
    )


if __name__ == "__main__":
    run()
