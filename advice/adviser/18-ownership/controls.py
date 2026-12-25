"""Replay overlap flags on the 369 manuscript rows of four archived image readers."""

import argparse
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2

from echoes import audit
from layout import ROOT, geometry, rect, segment_page

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "14-reread"))
from geometry import from_original


def measure(job):
    rec, pin, text = job
    cv2.setNumThreads(1)
    rgb = from_original(rec)
    seg = segment_page(rgb)
    rows = dict(enumerate(seg["lines"]))
    if [rect(l) for l in rows.values()] != pin or not set(text).issubset(rows):
        raise ValueError("bad segmentation")
    layout = geometry(rows, seg["stats"], seg["scale"], rgb.shape[1::-1])
    return rec["page"], {
        "readings": len(text),
        "pairs": [
            {"rows": a["rows"], "owned": a["owned"]}
            for a in layout["pairs"]
            if set(a["rows"]).issubset(text)
        ],
        "echoes": list(audit(text, layout)),
    }


def check(jobs):
    js = json.loads((ROOT / "reports/witnesses_eye_readings.json").read_text())
    by = defaultdict(dict)
    for r in js["rows"]:
        if r["reader"] in ("f0_a", "f0_b", "f2_a", "f2_b"):
            if r["row"] in by[r["page"]]:
                raise ValueError("two answers for a row")
            by[r["page"]][r["row"]] = r["reading"]
    reserved = set(
        json.loads((ROOT / "config/folds.json").read_text())["test_pages_excluded"]
    )
    if reserved.intersection(by) or sum(map(len, by.values())) != 369:
        raise ValueError("unexpected sample")
    pin = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    manifest = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    todo = [
        (r, pin[f"{r['page']:03d}"]["rows"], by[r["page"]])
        for r in manifest
        if r["page"] in by
    ]
    if len(todo) != len(by):
        raise ValueError("missing page")
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        return dict(pool.map(measure, todo))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=1)
    print(json.dumps(check(ap.parse_args().jobs), indent=2))
