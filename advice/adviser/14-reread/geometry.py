"""Blind row measurements. Pixels are used locally and never written."""

import argparse
import json
import sys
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
    raw = warp(rgb, np.asarray(rec["quad"], np.float32), rec["size"][1])
    a, b = rec["crop_x"]
    rgb = raw[:, a:b]
    if list(rgb.shape[1::-1]) != rec["size"]:
        raise ValueError(f"wrong shape on {rec['page']}")
    return np.ascontiguousarray(rgb)


def measure(seg):
    scale = seg["scale"]
    st = seg["stats"]
    for i, line in enumerate(seg["lines"]):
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


def run():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    opt = ap.parse_args()
    cv2.setNumThreads(1)
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "13-choices"))
    from compare import folds_data

    keys = {tuple(t["key"]) for _, rows in folds_data() for t, _, _ in rows}
    pages = {p for p, _ in keys}
    feats = {}
    for rec in json.loads((ROOT / "annotations/pages_manifest.json").read_text()):
        p = rec["page"]
        if p not in pages:
            continue
        seg = segment_page(from_original(rec))
        feats[str(p)] = list(measure(seg))
    missing = [(p, i) for p, i in keys if i >= len(feats[str(p)])]
    if missing:
        raise ValueError(f"Rows missing after segmentation {missing}")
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
