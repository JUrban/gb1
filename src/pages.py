"""Page extraction: photograph -> rectified single-page images.

Each photograph shows one sheet (two facing manuscript pages, or a single
leaf) lying on a grey table.  We

1. segment the cream paper from the grey/dark background by colour,
2. fit a quadrilateral to the sheet,
3. warp it to an upright rectangle (perspective correction),
4. split double sheets at the gutter (fold), located as the strongest
   vertical dark/bright ridge near the middle of the sheet.

Originals are never modified; everything here writes derived copies.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, asdict

import cv2
import numpy as np
from PIL import Image, ImageOps

PAGE_H = 2800  # output height (px) of a rectified page; close to native scale


def load_rgb(path: str) -> np.ndarray:
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    return np.asarray(im)


def paper_mask(rgb: np.ndarray) -> np.ndarray:
    """Binary mask of cream/yellowish paper. Works on a downscaled copy.

    Paper is brighter and yellower (Lab b*) than the grey table; the b*
    threshold is chosen per photo by Otsu among non-dark pixels because white
    balance drifts between shots.
    """
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
    L, b = lab[..., 0], lab[..., 2]
    bright = L > 70
    bb = cv2.GaussianBlur(b, (0, 0), 2)
    t, _ = cv2.threshold(bb[bright].reshape(-1, 1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    m = (bright & (bb > t)).astype(np.uint8) * 255
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k, iterations=3)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k, iterations=3)
    return m


def order_quad(pts: np.ndarray) -> np.ndarray:
    """Order 4 points as TL, TR, BR, BL."""
    pts = pts.reshape(4, 2).astype(np.float32)
    s = pts.sum(1)
    d = pts[:, 0] - pts[:, 1]
    return np.array([pts[s.argmin()], pts[d.argmax()], pts[s.argmax()], pts[d.argmin()]], np.float32)


def sheet_quad(mask: np.ndarray) -> np.ndarray | None:
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        return None
    c = max(cnts, key=cv2.contourArea)
    if cv2.contourArea(c) < 0.05 * mask.size:
        return None
    hull = cv2.convexHull(c)
    peri = cv2.arcLength(hull, True)
    for eps in (0.01, 0.02, 0.03, 0.05, 0.08):
        ap = cv2.approxPolyDP(hull, eps * peri, True)
        if len(ap) == 4:
            return order_quad(ap)
    return order_quad(cv2.boxPoints(cv2.minAreaRect(hull)))


def _quad_of(c) -> np.ndarray:
    hull = cv2.convexHull(c)
    peri = cv2.arcLength(hull, True)
    for eps in (0.01, 0.02, 0.03, 0.05, 0.08):
        ap = cv2.approxPolyDP(hull, eps * peri, True)
        if len(ap) == 4:
            return order_quad(ap)
    return order_quad(cv2.boxPoints(cv2.minAreaRect(hull)))


def second_leaf(mask: np.ndarray) -> np.ndarray | None:
    """Quad of a second sheet lying apart from the largest one (two loose leaves photographed side by side with table
    between them), or None.  It must be of comparable size (half the area of the largest or more) and beside it
    (their horizontal extents overlap by less than a tenth of the narrower one)."""
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cs = sorted(cnts, key=cv2.contourArea, reverse=True)
    if len(cs) < 2 or cv2.contourArea(cs[0]) < 0.05 * mask.size or cv2.contourArea(cs[1]) < 0.5 * cv2.contourArea(cs[0]):
        return None
    (x0, _, w0, _), (x1, _, w1, _) = cv2.boundingRect(cs[0]), cv2.boundingRect(cs[1])
    if min(x0 + w0, x1 + w1) - max(x0, x1) >= 0.1 * min(w0, w1):
        return None
    return _quad_of(cs[1])


def warp(rgb: np.ndarray, quad: np.ndarray, out_h: int) -> np.ndarray:
    tl, tr, br, bl = quad
    w = (np.linalg.norm(tr - tl) + np.linalg.norm(br - bl)) / 2
    h = (np.linalg.norm(bl - tl) + np.linalg.norm(br - tr)) / 2
    out_w = int(round(out_h * w / h))
    dst = np.array([[0, 0], [out_w - 1, 0], [out_w - 1, out_h - 1], [0, out_h - 1]], np.float32)
    M = cv2.getPerspectiveTransform(quad, dst)
    return cv2.warpPerspective(rgb, M, (out_w, out_h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def find_gutter(sheet: np.ndarray) -> int:
    """x position of the fold in a rectified double sheet."""
    g = cv2.cvtColor(sheet, cv2.COLOR_RGB2GRAY).astype(np.float32)
    h, w = g.shape
    band = g[int(0.05 * h): int(0.95 * h)]
    # background illumination per column (median is robust to ink)
    col = np.median(band, axis=0)
    col = cv2.GaussianBlur(col.reshape(1, -1), (0, 0), 3).ravel()
    grad = np.abs(np.gradient(col))
    lo, hi = int(0.46 * w), int(0.54 * w)
    # fold = sharp illumination step (two leaves lie at slightly different angles);
    # a mild prior keeps it near the geometric middle of the sheet
    prior = np.exp(-0.5 * ((np.arange(lo, hi) - w / 2) / (0.03 * w)) ** 2)
    x = lo + int(np.argmax(grad[lo:hi] * prior))
    return x


@dataclass
class PageRec:
    photo: str
    side: str            # 'L', 'R' or 'S' (single)
    quad: list           # sheet quad in original photo coordinates (TL,TR,BR,BL)
    sheet_w: int
    x0: int              # crop range in rectified sheet
    x1: int
    out: str


def extract(photo_path: str, out_dir: str, single: bool = False, rotate180: bool = False,
            scale: float = 0.25) -> list[PageRec]:
    rgb = load_rgb(photo_path)
    if rotate180:
        rgb = np.ascontiguousarray(rgb[::-1, ::-1])
    small = cv2.resize(rgb, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    q = sheet_quad(paper_mask(small))
    if q is None:
        raise RuntimeError(f"no sheet found in {photo_path}")
    quad = q / scale
    sheet = warp(rgb, quad, PAGE_H)
    stem = os.path.splitext(os.path.basename(photo_path))[0]
    h, w = sheet.shape[:2]
    recs = []
    q2 = None if single or w >= 0.95 * h else second_leaf(paper_mask(small))
    if q2 is not None:          # two loose leaves lying apart: each is a page; the left one in the photograph is L
        quad2 = q2 / scale
        sheet2 = warp(rgb, quad2, PAGE_H)
        if sheet2.shape[1] < 0.95 * sheet2.shape[0]:
            pair = sorted([(quad, sheet), (quad2, sheet2)], key=lambda t: float(t[0][:, 0].mean()))
            for side, (qd, sh) in zip("LR", pair):
                out = os.path.join(out_dir, f"{stem}_{side}.png")
                Image.fromarray(sh).save(out, compress_level=3)
                recs.append(PageRec(os.path.basename(photo_path), side, qd.tolist(), sh.shape[1], 0, sh.shape[1], out))
            return recs
    if single or w < 0.95 * h:  # one leaf only
        out = os.path.join(out_dir, f"{stem}_S.png")
        Image.fromarray(sheet).save(out, compress_level=3)
        recs.append(PageRec(os.path.basename(photo_path), "S", quad.tolist(), w, 0, w, out))
    else:
        gx = find_gutter(sheet)
        for side, (a, b) in (("L", (0, gx)), ("R", (gx, w))):
            out = os.path.join(out_dir, f"{stem}_{side}.png")
            Image.fromarray(sheet[:, a:b]).save(out, compress_level=3)
            recs.append(PageRec(os.path.basename(photo_path), side, quad.tolist(), w, a, b, out))
    return recs


def _job(args):
    path, out_dir = args
    try:
        return [asdict(r) for r in extract(path, out_dir)]
    except Exception as e:  # noqa
        return f"FAIL {path}: {e}"


if __name__ == "__main__":
    import sys
    from multiprocessing import Pool
    src, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    files = sorted(f for f in os.listdir(src) if f.startswith("P3060") and f.endswith(".JPG"))
    with Pool(16) as pool:
        res = pool.map(_job, [(os.path.join(src, f), out_dir) for f in files])
    allrecs = []
    for r in res:
        if isinstance(r, str):
            print(r)
        else:
            allrecs += r
    # manuscript page numbers: P3060466 = p.1 (single leaf); P3060467+k = pp. 2+2k | 3+2k
    for r in allrecs:
        n = int(r["photo"][5:8])
        r["page"] = 1 if n == 466 else 2 * (n - 466) + (1 if r["side"] == "R" else 0)
    json.dump(allrecs, open(os.path.join(out_dir, "pages.json"), "w"), indent=1)
    print(len(allrecs), "pages")


def extract_reshoots(src: str, out_dir: str, spec_path: str) -> list[dict]:
    """Rectify hand-annotated re-shoots (see annotations/reshoots.json)."""
    spec = json.load(open(spec_path))
    recs = []
    for photo, s in spec.items():
        if photo.startswith("_"):
            continue
        rgb = load_rgb(os.path.join(src, photo))
        if s["rotate180"]:
            rgb = np.ascontiguousarray(rgb[::-1, ::-1])
        k = rgb.shape[1] / s["preview_w"]
        for page, quad in s["pages"].items():
            q = np.array(quad, np.float32) * k
            img = warp(rgb, q, PAGE_H)
            out = os.path.join(out_dir, f"{os.path.splitext(photo)[0]}_p{int(page):03d}.png")
            Image.fromarray(img).save(out, compress_level=3)
            recs.append(dict(photo=photo, side="M", quad=q.tolist(), sheet_w=img.shape[1], x0=0,
                             x1=img.shape[1], out=out, page=int(page), rotate180=s["rotate180"]))
    return recs
