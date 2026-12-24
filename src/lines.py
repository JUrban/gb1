"""Line images: for every segmented line, a clean, deskewed, height-normalised
grey image that contains only the ink assigned to that line.

Normalisation: the page's text scale (median height of substantial stroke
groups) is mapped to NORM_SCALE px and the line is centred in a canvas of
LINE_H px, so that the same model can read pages written large or small.
"""
from __future__ import annotations

import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

from segment import segment_page, draw

LINE_H = 96
NORM_SCALE = 30.0


def line_image(seg: dict, L, pad: int = 6, zoom: float = 1.0):
    """zoom: extra enlargement on top of the scale normalisation, for a hand whose `text_scale` does not
    correspond to the same sign size as the manuscript's (Faulhaber's diaries: 1.35, see fh_pages.py)."""
    lab, st, d, scale = seg["lab"], seg["stats"], seg["darkness"], seg["scale"]
    x0, y0, x1, y1 = max(0, L.x0 - pad), max(0, L.y0 - pad), L.x1 + pad, L.y1 + pad
    sub_lab = lab[y0:y1, x0:x1]
    m = np.isin(sub_lab, L.cc).astype(np.uint8)
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    img = d[y0:y1, x0:x1] * m
    # deskew: weighted least-squares line through component centres
    ids = [i for i in L.cc if st[i, 4] >= 30]
    ang = 0.0
    if len(ids) >= 4 and (L.x1 - L.x0) > 6 * scale:
        cx = np.array([st[i, 0] + st[i, 2] / 2 for i in ids], np.float64)
        cy = np.array([st[i, 1] + st[i, 3] / 2 for i in ids], np.float64)
        w = np.sqrt(np.array([st[i, 4] for i in ids], np.float64))
        A = np.stack([cx, np.ones_like(cx)], 1) * w[:, None]
        slope = np.linalg.lstsq(A, cy * w, rcond=None)[0][0]
        ang = float(np.degrees(np.arctan(np.clip(slope, -0.2, 0.2))))
    f = NORM_SCALE / scale * zoom
    h, w_ = img.shape
    M = cv2.getRotationMatrix2D((w_ / 2, h / 2), ang, f)
    # new canvas
    cos, sin = abs(M[0, 0]), abs(M[0, 1])
    nw, nh = int(w_ * cos + h * sin) + 2, int(h * cos + w_ * sin) + 2
    M[0, 2] += nw / 2 - w_ / 2
    M[1, 2] += nh / 2 - h / 2
    rot = cv2.warpAffine(img, M, (nw, nh), flags=cv2.INTER_AREA if f < 1 else cv2.INTER_LINEAR)
    # centre vertically on ink mass, crop to LINE_H
    prof = rot.sum(1)
    if prof.sum() <= 0:
        return None, None
    cyy = float((np.arange(nh) * prof).sum() / prof.sum())
    top = int(round(cyy - LINE_H / 2))
    canvas = np.zeros((LINE_H, nw), np.float32)
    a, b = max(0, top), min(nh, top + LINE_H)
    canvas[a - top:b - top] = rot[a:b]
    cols = np.nonzero(canvas.max(0) > 0.08)[0]
    if len(cols) == 0:
        return None, None
    c0, c1 = max(0, cols[0] - 4), min(nw, cols[-1] + 5)
    canvas = canvas[:, c0:c1]
    geom = dict(x0=int(x0), y0=int(y0), x1=int(x1), y1=int(y1), angle=round(ang, 3), f=round(f, 4),
                M=[[round(float(v), 5) for v in row] for row in M], top=top, c0=int(c0))
    return (np.clip(canvas, 0, 1) * 255).astype(np.uint8), geom


def process(page: int, root: str = "/project"):
    rgb = np.asarray(Image.open(f"{root}/data/pages/p{page:03d}.png").convert("RGB"))
    seg = segment_page(rgb)
    out_dir = f"{root}/data/lines/p{page:03d}"
    os.makedirs(out_dir, exist_ok=True)
    recs = []
    for k, L in enumerate(seg["lines"]):
        img, geom = line_image(seg, L)
        if img is None:
            continue
        Image.fromarray(img).save(f"{out_dir}/l{k:02d}.png")
        recs.append(dict(line=k, bbox=[int(L.x0), int(L.y0), int(L.x1), int(L.y1)], yc=round(L.yc, 1), geom=geom,
                         ink=int(sum(seg["stats"][i, 4] for i in L.cc)),
                         tokens=[[int(t.x0), int(t.y0), int(t.x1), int(t.y1)] for t in L.tokens], w=int(img.shape[1])))
    json.dump(dict(page=page, scale=float(seg["scale"]), size=[rgb.shape[1], rgb.shape[0]], lines=recs),
              open(f"{root}/data/lines/p{page:03d}.json", "w"))
    v = draw(rgb, seg)
    os.makedirs(f"{root}/data/seg_preview", exist_ok=True)
    Image.fromarray(v).resize((v.shape[1] // 2, v.shape[0] // 2)).save(f"{root}/data/seg_preview/p{page:03d}.jpg", quality=80)
    return page, seg["scale"], len(recs)


if __name__ == "__main__":
    from multiprocessing import Pool
    pages = [int(a) for a in sys.argv[1:]] or list(range(1, 126))
    with Pool(16) as pool:
        res = pool.map(process, pages)
    sc = [r[1] for r in res]; nl = [r[2] for r in res]
    print("pages", len(res), "scale min/med/max", min(sc), float(np.median(sc)), max(sc), "lines total", sum(nl),
          "per page min/med/max", min(nl), float(np.median(nl)), max(nl))
