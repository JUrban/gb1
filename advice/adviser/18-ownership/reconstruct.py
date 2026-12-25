"""Recreate only the 15 already scored page images. No transcription inputs."""

import argparse
import json
import shutil
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
from pages import extract

PAGES = (*range(1, 12), 13, 20, 21, 90)


def mapping():
    pages = json.loads((ROOT / "annotations/ms1927/mapping.json").read_text())["pages"]
    names = {p: name for name, p in pages.items() if p in PAGES}
    if set(names) != set(PAGES):
        raise ValueError("missing manuscript page")
    return names


def run(d):
    cv2.setNumThreads(1)
    names = mapping()
    photos = defaultdict(list)
    for p, stem in names.items():
        photos[stem.rsplit("_", 1)[0]].append(p)
    d.mkdir(exist_ok=False, parents=True)
    with tempfile.TemporaryDirectory(dir=d) as work:
        for ph, nums in photos.items():
            got = extract(ROOT / "photos/PB-Vorl1927" / f"{ph}.jpeg", work)
            lookup = {Path(r.out).stem: Path(r.out) for r in got}
            for p in nums:
                shutil.move(lookup[names[p]], d / f"p{p:03d}.png")
    print(len(names), "private pages under manuscript numbers")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    run(ap.parse_args().out)
