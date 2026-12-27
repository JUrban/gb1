"""Inspect p. 28 below the bottom of the standard view, preserving its coordinates."""

import argparse
import json
from pathlib import Path

import cv2
import numpy as np

from links87 import ROOT, darkness, from_original, ink_mask, manifest


def extend():
    from pages import load_rgb

    rec = manifest()[28]
    spec = json.loads((ROOT / "annotations/reshoots.json").read_text())[rec["photo"]]
    src = load_rgb(ROOT / "photos/PB-Lect29-30" / rec["photo"])
    if spec["rotate180"] or rec["crop_x"][0] != 0:
        raise ValueError("unexpected view")
    w, h = rec["size"]
    quad = np.array(spec["pages"]["28"], np.float32) * (
        src.shape[1] / spec["preview_w"]
    )
    dest = np.array([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]], np.float32)
    mat = cv2.getPerspectiveTransform(quad, dest)
    rgb = cv2.warpPerspective(
        src, mat, (w, h + 130), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE
    )
    np.testing.assert_array_equal(rgb[:h], from_original(rec))
    return rgb, h


def measure(rgb, h):
    """Central band only. Omit the adjacent leaf, paper edge and shadow."""
    ink = ink_mask(darkness(rgb))
    _, labels, stats, _ = cv2.connectedComponentsWithStats(ink)
    parts = []
    for i, (x, y, w, t, a) in enumerate(stats[1:], 1):
        if not (
            300 <= x and x + w <= 1460 and y + t > h and y + t <= h + 80 and a >= 60
        ):
            continue
        extra = int((labels[max(h, y) : y + t, x : x + w] == i).sum())
        parts.append(
            dict(
                box=list(map(int, (x, y, w, t))),
                pixels=int(a),
                below=extra,
                whole=bool(y >= h),
            )
        )
    return {
        "previous_height": h,
        "wholly_below": sum(r["whole"] for r in parts),
        "crossing": sum(not r["whole"] for r in parts),
        "ink_below": sum(r["below"] for r in parts),
        "parts": parts,
    }


def save_strips(dest, rgb, h):
    if dest.resolve().is_relative_to(ROOT):
        raise ValueError("keep the photos outside the checkout")
    dest.mkdir(exist_ok=False, mode=0o700)
    for name, strip in {
        "bottom": rgb[h - 195 :],
        "box": rgb[2220:2520, 1450:],
        "original": rgb[h - 195 : h],
    }.items():
        if not cv2.imwrite(
            str(dest / f"{name}.png"), cv2.cvtColor(strip, cv2.COLOR_RGB2BGR)
        ):
            raise OSError("cannot write strip")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--strips", type=Path)
    opts = ap.parse_args()
    view, h = extend()
    print(json.dumps(measure(view, h), indent=2))
    if opts.strips:
        save_strips(opts.strips, view, h)
