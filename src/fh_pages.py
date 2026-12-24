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


def _rows(m, scale, pitch=None):
    """One pass of the row finder on an ink mask.  Returns (row id per pixel, 0 = none; number of
    rows; pitch; shear; the mask with touching rows cut apart)."""
    H, W = m.shape
    ys, xs = np.nonzero(m)
    none = (np.zeros(m.shape, np.int32), 0, pitch, 0.0, m)
    if len(ys) < 150:
        return none

    def rows_of(sh):
        return np.clip(np.round(ys - sh * (xs - W / 2)).astype(int), 0, H - 1)

    def profile(sh, sig):
        p = np.bincount(rows_of(sh), minlength=H).astype(np.float32)
        return cv2.GaussianBlur(p[:, None], (0, 0), sigmaX=1e-3, sigmaY=sig)[:, 0]

    shears = np.arange(-0.06, 0.0601, 0.0025)
    sh = float(shears[int(np.argmax([float((profile(s_, 0.15 * scale) ** 2).sum()) for s_ in shears]))])
    if pitch is None:
        p = profile(sh, 0.15 * scale)
        q = p - p.mean()
        ac = np.correlate(q, q, "full")[H - 1:]
        lo, hi = int(1.2 * scale), int(5.0 * scale)
        seg_ac = ac[lo:hi]
        loc = [j for j in range(1, len(seg_ac) - 1) if seg_ac[j] >= seg_ac[j - 1] and seg_ac[j] >= seg_ac[j + 1] and seg_ac[j] >= 0.3 * seg_ac.max()]
        pitch = float(lo + (loc[0] if loc else int(np.argmax(seg_ac))))    # the first strong peak: not twice the spacing
    p = profile(sh, 0.14 * pitch)
    win = int(0.5 * pitch)
    mx = cv2.dilate(p[:, None], np.ones((2 * win + 1, 1), np.uint8))[:, 0]
    pk = np.nonzero((p >= mx - 1e-6) & (p > 0))[0]
    if len(pk) == 0:
        return none
    pk = pk[np.insert(np.diff(pk) > 1, 0, True)]                    # plateaus: first row
    pk = pk[p[pk] >= 0.06 * np.percentile(p[pk], 80)]
    if len(pk) == 0:
        return none
    val = np.array([pk[j] + int(np.argmin(p[pk[j]:pk[j + 1] + 1])) for j in range(len(pk) - 1)], int)
    rows = rows_of(sh)
    band = np.searchsorted(val, rows, side="right")                 # row index of every ink pixel
    _, lab = cv2.connectedComponents(m, connectivity=8)
    cnt = np.zeros((int(lab.max()) + 1, len(pk)), np.int32)
    np.add.at(cnt, (lab[ys, xs], band), 1)
    m2 = m.copy()
    if len(val):
        big = (cnt >= np.maximum(60, 0.2 * cnt.sum(1)[:, None])).sum(1) >= 2    # ink of one group in two rows: the rows touch
        bp = big[lab[ys, xs]]
        cut = bp & ((np.abs(rows - val[np.clip(band, 0, len(val) - 1)]) <= 1) | (np.abs(rows - val[np.clip(band - 1, 0, len(val) - 1)]) <= 1))
        m2[ys[cut], xs[cut]] = 0
    n2, lab2 = cv2.connectedComponents(m2, connectivity=8)
    ys2, xs2 = np.nonzero(m2)
    band2 = np.searchsorted(val, np.clip(np.round(ys2 - sh * (xs2 - W / 2)).astype(int), 0, H - 1), side="right")
    cnt2 = np.zeros((n2, len(pk)), np.int32)
    np.add.at(cnt2, (lab2[ys2, xs2], band2), 1)
    home = cnt2.argmax(1) + 1
    home[0] = 0
    return home[lab2].astype(np.int32), len(pk), pitch, sh, m2


def _rows_strips(m, pitch):
    """Rows of a block whose rows do not share one slant: row profiles in overlapping vertical
    strips, the usual number of peaks per strip = number of rows, boundaries between them
    interpolated from the strips that show that number.  Same return value as `_rows`."""
    H, W = m.shape
    ys, xs = np.nonzero(m)
    none = (np.zeros(m.shape, np.int32), 0, pitch, 0.0, m)
    if len(ys) < 400:
        return none
    xa, xb = int(xs.min()), int(xs.max()) + 1
    sw = max(160, (xb - xa) // 5)
    found = []
    for c in range(xa + sw // 2, xb - sw // 4, sw // 2):
        sel = (xs >= c - sw // 2) & (xs < c + sw // 2)
        if sel.sum() < 150:
            continue
        p = np.bincount(ys[sel], minlength=H).astype(np.float32)
        p = cv2.GaussianBlur(p[:, None], (0, 0), sigmaX=1e-3, sigmaY=0.13 * pitch)[:, 0]
        win = int(0.33 * pitch)
        mx = cv2.dilate(p[:, None], np.ones((2 * win + 1, 1), np.uint8))[:, 0]
        pk = np.nonzero((p >= mx - 1e-6) & (p > 0))[0]
        if len(pk) == 0:
            continue
        pk = pk[np.insert(np.diff(pk) > 1, 0, True)]
        pk = pk[p[pk] >= 0.25 * p[pk].max()]
        found.append((c, pk, [pk[j] + int(np.argmin(p[pk[j]:pk[j + 1] + 1])) for j in range(len(pk) - 1)]))
    if not found:
        return none
    nr = int(np.median([len(f[1]) for f in found]))
    anchors = [f for f in found if len(f[1]) == nr]
    if nr < 2 or len(anchors) < max(2, len(found) // 3):
        return none
    ax = np.array([f[0] for f in anchors], np.float64)
    band = np.zeros(len(ys), np.int32)
    near = np.zeros(len(ys), bool)
    for j in range(nr - 1):
        v = np.interp(xs, ax, np.array([f[2][j] for f in anchors], np.float64))
        band += ys > v
        near |= np.abs(ys - v) <= 1
    _, lab = cv2.connectedComponents(m, connectivity=8)
    cnt = np.zeros((int(lab.max()) + 1, nr), np.int32)
    np.add.at(cnt, (lab[ys, xs], band), 1)
    big = (cnt >= np.maximum(60, 0.2 * cnt.sum(1)[:, None])).sum(1) >= 2
    cut = big[lab[ys, xs]] & near
    m2 = m.copy()
    m2[ys[cut], xs[cut]] = 0
    n2, lab2 = cv2.connectedComponents(m2, connectivity=8)
    keep = ~cut
    cnt2 = np.zeros((n2, nr), np.int32)
    np.add.at(cnt2, (lab2[ys[keep], xs[keep]], band[keep]), 1)
    home = cnt2.argmax(1) + 1
    home[0] = 0
    return home[lab2].astype(np.int32), nr, pitch, 0.0, m2


def profile_lines(seg):
    """Text lines of a diary page from the row profile of its ink.

    The manuscript segmenter follows ridges and joins fragments; on these pages (close, straight,
    full-width lines whose loops touch the neighbours) it joins whole rows.  Here: shear the ink so
    that the rows are level (the shear that makes the row profile most peaked), take the row
    profile of the ink pixels, the line pitch from its autocorrelation, one line per peak, a
    boundary at the minimum between two peaks.  A stroke group with a good part of its ink on both
    sides of a boundary (two rows that touch) is cut there; then every group goes to the row that
    holds most of it.  A row that still comes out taller than a line (rows written at another
    slant than the rest of the page) is put through the same procedure on its own, and if that
    does not part it, through `_rows_strips`.
    Rewrites seg["mask"/"lab"/"stats"/"cen"]; returns Line objects for `lines.line_image`."""
    from segment import _mk_line
    m, scale = seg["mask"], seg["scale"]
    H, W = m.shape
    rid, n, pitch, sh, m2 = _rows(m, scale)
    if n == 0:
        return []
    for _ in range(2):
        nxt = int(rid.max()) + 1
        for r in range(1, nxt):
            ys, xs = np.nonzero(rid == r)
            if len(ys) < 400:
                continue
            rr = ys - sh * (xs - W / 2)
            if np.percentile(rr, 96) - np.percentile(rr, 4) <= 1.35 * pitch:
                continue
            sub = np.zeros_like(m2); sub[ys, xs] = 1
            rid_s, n_s, _, _, m_s = _rows(sub, scale, pitch)
            if len(np.unique(rid_s[rid_s > 0])) < 2:
                rid_s, n_s, _, _, m_s = _rows_strips(sub, pitch)
            if len(np.unique(rid_s[rid_s > 0])) < 2:
                continue
            m2[(sub > 0) & (m_s == 0)] = 0
            rid[sub > 0] = 0
            sel = rid_s > 0
            rid[sel] = rid_s[sel] + nxt
            nxt = int(rid.max()) + 1
    _, lab, st, cen = cv2.connectedComponentsWithStats(m2, connectivity=8)
    ys, xs = np.nonzero(m2)
    rowof = np.zeros(len(st), np.int32)
    rowof[lab[ys, xs]] = rid[ys, xs]
    lines = []
    for r in np.unique(rowof[rowof > 0]):
        sel = [int(i) for i in np.nonzero(rowof == r)[0] if st[i, 4] >= 5]
        if sel and sum(st[i, 4] for i in sel) >= 120:
            lines.append(_mk_line(sel, st, cen))
    seg.update(mask=m2, lab=lab, stats=st, cen=cen, pitch=pitch, shear=sh)
    return lines


def one(job):
    from segment import clean_mask, components, text_scale
    from ink import darkness, ink_mask
    from lines import line_image
    scan, sub, zoom = job
    rel = os.path.relpath(scan, f"{SRC}/scans")[:-4]
    out = f"{ROOT}/data/fh/{sub}/{rel}"
    os.makedirs(out, exist_ok=True)
    rgb = cv2.cvtColor(cv2.imread(scan), cv2.COLOR_BGR2RGB)
    x0, y0, x1, y1 = crop_page(rgb)
    if x1 - x0 < 0.4 * rgb.shape[1] or y1 - y0 < 0.4 * rgb.shape[0]:
        json.dump(dict(scan=rel, error="no page found", lines=[]), open(f"{out}/index.json", "w"))
        return rel, 0
    page = rgb[y0:y1, x0:x1]
    try:
        d = darkness(page)
        m = clean_mask(ink_mask(d))
        lab, st, cen, keep = components(m)
        seg = dict(mask=m, darkness=d, lab=lab, stats=st, cen=cen, scale=text_scale(st, keep))
        seg["lines"] = profile_lines(seg)
    except Exception as e:
        json.dump(dict(scan=rel, error=repr(e), lines=[]), open(f"{out}/index.json", "w"))
        return rel, 0
    res = []
    for k, L in enumerate(sorted(seg["lines"], key=lambda l: (l.y0 + l.y1) / 2)):
        img, geom = line_image(seg, L, zoom=zoom)
        if img is None or img.shape[1] < 60 * zoom:
            continue
        cv2.imwrite(f"{out}/l{k:02d}.png", img)
        res.append(dict(line=k, img=f"{out}/l{k:02d}.png", w=int(img.shape[1]), bbox=[geom["x0"], geom["y0"], geom["x1"], geom["y1"]]))
    json.dump(dict(scan=rel, crop=[int(x0), int(y0), int(x1), int(y1)], size=[int(page.shape[1]), int(page.shape[0])],
                   scale=round(float(seg["scale"]), 2), zoom=zoom, pitch=seg.get("pitch"), shear=seg.get("shear"), lines=res), open(f"{out}/index.json", "w"))
    return rel, len(res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--sub", default="lines", help="folder under data/fh for the line images")
    ap.add_argument("--zoom", type=float, default=1.0,
                    help="enlargement of the line images on top of the scale normalisation.  At 1.0 the diary lines come out at about "
                         "0.7 of the size of the manuscript's lines (ink height 40 against 54 px: code audit of 24 Dec 2026); 1.35 "
                         "matches them.  The rows and their numbers do not depend on it, so alignments carry over (fh_export --sub)")
    a = ap.parse_args()
    scans = sorted(glob.glob(f"{SRC}/scans/*/*.jpg") + glob.glob(f"{SRC}/scans/*/*/*.jpg"))      # diary volumes; supplements lie one level deeper
    todo = [s for s in scans if not os.path.exists(f"{ROOT}/data/fh/{a.sub}/{os.path.relpath(s, SRC + '/scans')[:-4]}/index.json")]
    n = 0
    with Pool(a.workers) as pool:
        for rel, k in pool.imap_unordered(one, [(s, a.sub, a.zoom) for s in todo]):
            n += k
    print(f"{len(scans)} scans, {len(todo)} new, {n} new lines")
