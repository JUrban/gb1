"""Faulhaber scans -> cropped page -> normalised line images.

    python src/fh_pages.py [--workers 6]      (incremental: scans already done are skipped)

A scan shows the open volume on a dark ground, usually with a sliver of the facing page.  The page
is the widest run of paper-bright columns (and rows); it is cropped, text lines are found with the
manuscript segmenter and normalised like every other line image (src/lines.py).

    data/fh/lines/VOLUME/SCAN/lKK.png, data/fh/lines/VOLUME/SCAN/index.json
"""
import argparse, glob, json, os, sys
from multiprocessing import Pool

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = "/project"
SRC = f"{ROOT}/faulhaber"


def longest_run(ok):
    best = (0, 0); s = None
    for i, v in enumerate(list(ok) + [False]):
        if v and s is None:
            s = i
        elif not v and s is not None:
            if i - s > best[1] - best[0]:
                best = (s, i)
            s = None
    return best


def crop_page(rgb):
    """Bounding box (x0, y0, x1, y1) of the page that is fully in view.

    1. The dark ground: writing is removed by a closing along the direction of the edge looked for
       (strokes are short, the edge of the paper is long); the page is the longest run of columns /
       rows brighter than half-way between ground and paper.
    2. The facing page and the edges of the leaves below show as a strip of ink at the side, separated
       from the text block by a band without ink (gutter, margin): the widest ink-free band in the outer
       sixth is found on each side and everything beyond it is cut off."""
    from ink import darkness, ink_mask
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    f = 4
    sm = cv2.resize(g, (g.shape[1] // f, g.shape[0] // f), interpolation=cv2.INTER_AREA)
    h, w = sm.shape
    paper = float(np.percentile(sm[h // 4:3 * h // 4, w // 4:3 * w // 4], 80))
    ground = float(np.percentile(sm, 3))
    thr = ground + 0.5 * (paper - ground)
    v = cv2.morphologyEx(sm, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (1, 61)))
    x0, x1 = longest_run(np.median(v[h // 6:5 * h // 6], axis=0) > thr)
    if x1 - x0 < 12:
        return 0, 0, 0, 0
    hz = cv2.morphologyEx(sm, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (61, 1)))
    y0, y1 = longest_run(np.median(hz[:, x0 + (x1 - x0) // 6: x1 - (x1 - x0) // 6], axis=1) > thr)
    x0, y0, x1, y1 = (x0 + 2) * f, (y0 + 2) * f, (x1 - 2) * f, (y1 - 2) * f
    if x1 - x0 < 200 or y1 - y0 < 200:
        return x0, y0, x1, y1
    m = ink_mask(darkness(rgb[y0:y1, x0:x1])) > 0
    W = m.shape[1]
    col = m[m.shape[0] // 10: 9 * m.shape[0] // 10].sum(0) > 0
    zone, need = W // 6, max(10, W // 90)

    def band(idx):
        """Widest ink-free run among the columns idx (given from the outside inwards) that has ink outside it."""
        best = None; run = 0; seen_ink = False
        for k, c in enumerate(idx):
            if col[c]:
                if run >= need and seen_ink_before[0] and (best is None or run > best[0]):
                    best = (run, idx[k - 1])            # innermost column of the band
                run = 0; seen_ink = True
            else:
                if run == 0:
                    seen_ink_before[0] = seen_ink
                run += 1
        return best

    seen_ink_before = [False]
    bl = band(list(range(0, zone)))
    seen_ink_before = [False]
    br = band(list(range(W - 1, W - 1 - zone, -1)))
    if bl:
        x0 += bl[1] - 2
    if br:
        x1 -= (W - 1 - br[1]) - 2
    return x0, y0, x1, y1


def one(scan):
    from segment import segment_page
    from lines import line_image
    rel = os.path.relpath(scan, f"{SRC}/scans")[:-4]
    out = f"{ROOT}/data/fh/lines/{rel}"
    os.makedirs(out, exist_ok=True)
    rgb = cv2.cvtColor(cv2.imread(scan), cv2.COLOR_BGR2RGB)
    x0, y0, x1, y1 = crop_page(rgb)
    if x1 - x0 < 0.4 * rgb.shape[1] or y1 - y0 < 0.4 * rgb.shape[0]:
        json.dump(dict(scan=rel, error="no page found", lines=[]), open(f"{out}/index.json", "w"))
        return rel, 0
    page = rgb[y0:y1, x0:x1]
    try:
        seg = segment_page(page)
    except Exception as e:
        json.dump(dict(scan=rel, error=repr(e), lines=[]), open(f"{out}/index.json", "w"))
        return rel, 0
    res = []
    for k, L in enumerate(sorted(seg["lines"], key=lambda l: (l.y0 + l.y1) / 2)):
        img, geom = line_image(seg, L)
        if img is None or img.shape[1] < 60:
            continue
        cv2.imwrite(f"{out}/l{k:02d}.png", img)
        res.append(dict(line=k, img=f"{out}/l{k:02d}.png", w=int(img.shape[1]), bbox=[geom["x0"], geom["y0"], geom["x1"], geom["y1"]]))
    json.dump(dict(scan=rel, crop=[int(x0), int(y0), int(x1), int(y1)], size=[int(page.shape[1]), int(page.shape[0])],
                   scale=round(float(seg["scale"]), 2), lines=res), open(f"{out}/index.json", "w"))
    return rel, len(res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    scans = sorted(glob.glob(f"{SRC}/scans/*/*.jpg"))
    todo = [s for s in scans if not os.path.exists(f"{ROOT}/data/fh/lines/{os.path.relpath(s, SRC + '/scans')[:-4]}/index.json")]
    n = 0
    with Pool(a.workers) as pool:
        for rel, k in pool.imap_unordered(one, todo):
            n += k
    print(f"{len(scans)} scans, {len(todo)} new, {n} new lines")
