#!/usr/bin/env python
"""Does the straightened page cut through writing?  An audit of the four edges of every page.

The page stage fits a quadrilateral to the sheet and warps it to a rectangle (src/pages.py).  Where the
quadrilateral lies inside the paper, writing at the edge is cut off and no later stage can know: the line
finder, the recogniser and every reader work from the rectangle.  (Found by the other worker on page 28 of
1929/30, notes 87 and 88 under advice/adviser; this is an implementation of our own for all manuscripts.)

    python scripts/edge_audit.py scan 2930|1927|1934 OUT.tsv [--margin 130] [--strips DIR] [--jobs 8]
    python scripts/edge_audit.py compare OUT.tsv SURVEY.tsv REVIEW.tsv     # against labels made by eye
    python scripts/edge_audit.py strip 2930|1927|1934 NAME top|bottom|left|right OUT.png

`scan` rebuilds every page from its photograph with the same transform, MARGIN pixels wider on all four
sides, puts the stored page into its middle (so the old page is in it pixel for pixel; the two warps differ
by rounding, which the table records), and measures the ink on the far side of each old
edge: `crossing` is the area, beyond the edge, of strokes that run across it (at least 5 px on both sides);
`beyond` is the area of strokes that lie wholly beyond it, on paper; `at_end` is the area of strokes across
the edge that lie along the end of the paper (the paper's own edge, a shadow, or writing that reaches it).
An edge is flagged when a stroke crosses it with paper around it.  The measure orders a review; it reads nothing.  A line that lies wholly beyond the edge has no
crossing stroke, so `beyond` and `paper` (how far the paper goes on) are in the table too.

Photographs are only read.  Strips are pictures and stay outside Git.
"""
import argparse, csv, json, os, re, sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from src.ink import darkness                                    # noqa: E402
from src.pages import PAGE_H, load_rgb                          # noqa: E402

EDGES = ("top", "bottom", "left", "right")
RING = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))
RESERVED = {25, 45, 64, 85, 91, 113}                            # test pages of 1929/30: not opened, not measured
_alnum = lambda t: re.sub(r"[^A-Za-z0-9]", "", t)


def photo_dir(name, root=None):
    """A supplied photograph folder by its letters and digits (two names hold a character no text file keeps)."""
    root = root or HERE
    for d in sorted(os.listdir(root)):
        if d.startswith("PB-") and os.path.isdir(os.path.join(root, d)) and _alnum(d) == _alnum(name):
            return os.path.join(root, d)
    raise FileNotFoundError(name)


def _notebook(run, folder, root):
    """Page records of a pipeline run: the crop of a leaf in its sheet from the widths of the stored pages."""
    recs = json.load(open(os.path.join(root, run, "pages.json"), encoding="utf-8"))
    out = []
    for r in recs:
        img = os.path.join(root, run, r["image"])
        out.append(dict(name=r["name"], photo=os.path.join(photo_dir(folder, root), r["photo"]), quad=r["quad"], side=r["side"],
                        rotate180=bool(r.get("rotate180", False)), image=img, crop=None))
    return out


def records(ms, root=None):
    root = root or HERE
    if ms == "2930":
        man = json.load(open(os.path.join(root, "annotations/pages_manifest.json"), encoding="utf-8"))
        d = photo_dir("PB-Lect29-30", root)
        return [dict(name=f"p{r['page']:03d}", photo=os.path.join(d, r["photo"]), quad=r["quad"], side=r["side"], rotate180=r["rotate180"],
                     image=os.path.join(root, r["image"]), crop=tuple(r["crop_x"])) for r in man if r["page"] not in RESERVED]
    if ms == "1927":
        return _notebook("data/ms1927/N79", "PB-Vorl1927", root)   # the run that holds every page of the edition
    if ms == "1934":
        return _notebook("data/ms1934/run", "PB-Lect34LogKalk", root)
    raise SystemExit(f"unknown manuscript {ms}")


def transform(quad, out_h=PAGE_H):
    """The page stage's perspective transform and the width of the straightened sheet (src/pages.py, warp)."""
    q = np.array(quad, np.float32)
    tl, tr, br, bl = q
    w = (np.linalg.norm(tr - tl) + np.linalg.norm(br - bl)) / 2
    h = (np.linalg.norm(bl - tl) + np.linalg.norm(br - tr)) / 2
    out_w = int(round(out_h * w / h))
    dst = np.array([[0, 0], [out_w - 1, 0], [out_w - 1, out_h - 1], [0, out_h - 1]], np.float32)
    return cv2.getPerspectiveTransform(q, dst), out_w


def crop_of(rec, out_w):
    """Columns of the leaf in its straightened sheet."""
    if rec.get("crop"):
        return int(rec["crop"][0]), int(rec["crop"][1])
    if rec["side"] in ("S", "M") or not os.path.exists(rec["image"]):
        return 0, out_w
    pw = cv2.imread(rec["image"], cv2.IMREAD_UNCHANGED).shape[1]
    return (0, pw) if rec["side"] == "L" else (out_w - pw, out_w)


def extended(rgb, rec, m, out_h=PAGE_H):
    """(page with m more pixels on every side, mask of pixels the camera frame holds, page width)."""
    M, out_w = transform(rec["quad"], out_h)
    x0, x1 = crop_of(rec, out_w)
    T = np.array([[1, 0, m - x0], [0, 1, m], [0, 0, 1]], np.float64)
    size = (x1 - x0 + 2 * m, out_h + 2 * m)
    ext = cv2.warpPerspective(rgb, T @ M, size, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    ok = cv2.warpPerspective(np.full(rgb.shape[:2], 255, np.uint8), T @ M, size, flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return ext, ok, x1 - x0


def threshold(d):
    """The ink threshold of src/ink.py (Otsu among clearly non-paper pixels), on the old page only."""
    v = (d[d > 0.08] * 255).astype(np.uint8)
    if v.size < 100:
        return 1.0
    t, _ = cv2.threshold(v.reshape(-1, 1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return t / 255.0


def _level(inner, m, close=True):
    """A smooth map of the page's own level of a channel, carried outwards over the extension."""
    q = cv2.resize(inner, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    if close:
        q = cv2.morphologyEx(q, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    else:
        q = cv2.medianBlur(q.astype(np.uint8), 41).astype(np.float32)
    q = cv2.resize(cv2.GaussianBlur(q, (0, 0), 8), (inner.shape[1], inner.shape[0]), interpolation=cv2.INTER_LINEAR)
    return cv2.copyMakeBorder(q, m, m, m, m, cv2.BORDER_REPLICATE)


def off_paper(ext, ok, m, ink=None, lo=0.72, hi=1.15, db=7, area=4000):
    """Where the extension is not the page's paper: outside the camera frame, or a large region clearly darker,
    clearly lighter or clearly less yellow than the page (a grey table, a white one, a shadow at the fold)."""
    r = cv2.medianBlur(ext[..., 0], 9).astype(np.float32)
    yb = cv2.medianBlur(cv2.cvtColor(ext, cv2.COLOR_RGB2LAB)[..., 2], 9).astype(np.float32)
    lr, lb = _level(r[m:-m, m:-m], m), _level(yb[m:-m, m:-m], m, close=False)
    other = ((r < lo * lr) | (r > hi * lr) | (yb < lb - db) | (ok == 0)).astype(np.uint8)
    if ink is not None:                                          # a stroke that reaches the end of the paper is not table
        other[(cv2.dilate(ink, np.ones((5, 5), np.uint8)) > 0) & (ok > 0)] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(other, connectivity=8)
    keep = np.zeros(n, bool)
    keep[1:] = st[1:, cv2.CC_STAT_AREA] >= area
    return keep[lab] | (ok == 0)


def measure(ext, ok, pw, m, out_h=PAGE_H, lo_frac=0.55):
    """Per edge: crossing and beyond ink areas, the pieces, how far the paper goes on, the largest piece."""
    d = darkness(ext)
    hi = threshold(d[m:m + out_h, m:m + pw])
    weak = (d > hi * lo_frac).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(weak, connectivity=8)
    off = off_paper(ext, ok, m, weak)
    H, W = weak.shape
    peak = np.zeros(n, np.float32)
    np.maximum.at(peak, lab.ravel(), d.ravel())
    res = {e: dict(crossing=0, beyond=0, pieces=0, whole=0, at_end=0, box="-") for e in EDGES}
    lim = dict(top=m, bottom=m + out_h, left=m, right=m + pw)
    for e in EDGES:                                              # how far the paper goes on, in pixels (median over the edge)
        if e in ("top", "bottom"):
            band = off[:m, m:m + pw][::-1] if e == "top" else off[m + out_h:, m:m + pw]
            first = np.where(band.any(0), band.argmax(0), m)
        else:
            band = off[m:m + out_h, :m][:, ::-1] if e == "left" else off[m:m + out_h, m + pw:]
            first = np.where(band.any(1), band.argmax(1), m)
        res[e]["paper"] = int(np.median(first))
        res[e]["frame"] = round(float((ok[:m, m:m + pw] if e == "top" else ok[m + out_h:, m:m + pw] if e == "bottom" else
                                       ok[m:m + out_h, :m] if e == "left" else ok[m:m + out_h, m + pw:]).mean() / 255), 2)
    best = {e: 0 for e in EDGES}
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < 60 or peak[i] < max(hi, 0.35) or max(w, h) > 300 or min(w, h) < 6:
            continue
        if x <= 0 or y <= 0 or x + w >= W or y + h >= H:        # runs out of the extension: an edge of paper, a shadow
            continue
        for e in EDGES:
            if e in ("top", "bottom"):
                c = x + w / 2 - m
                if not 0.05 * pw <= c <= 0.95 * pw:
                    continue
                inn = (y + h - lim[e]) if e == "top" else (lim[e] - y)
                out = (lim[e] - y) if e == "top" else (y + h - lim[e])
                sub = (slice(y, min(y + h, lim[e])) if e == "top" else slice(max(y, lim[e]), y + h), slice(x, x + w))
            else:
                c = y + h / 2 - m
                if not 0.03 * out_h <= c <= 0.97 * out_h:
                    continue
                inn = (x + w - lim[e]) if e == "left" else (lim[e] - x)
                out = (lim[e] - x) if e == "left" else (x + w - lim[e])
                sub = (slice(y, y + h), slice(x, min(x + w, lim[e])) if e == "left" else slice(max(x, lim[e]), x + w))
            if out < 5:
                continue
            part = lab[sub] == i
            area = int(part.sum())
            if area < 40:
                continue
            ys, xs = slice(max(sub[0].start - 6, 0), sub[0].stop + 6), slice(max(sub[1].start - 6, 0), sub[1].stop + 6)
            around = cv2.dilate((lab[ys, xs] == i).astype(np.uint8), RING) > 0
            around &= weak[ys, xs] == 0                          # the paper next to the stroke, not the stroke
            if around.sum() and off[ys, xs][around].mean() > 0.15:
                if inn >= 5:                                     # along the end of the paper: the edge itself, a shadow,
                    res[e]["at_end"] += area                     # or a stroke that reaches it; a second queue, no flag
                continue
            if inn >= 5:
                res[e]["crossing"] += area; res[e]["pieces"] += 1
            elif inn <= 0 and a >= 60:
                res[e]["beyond"] += area; res[e]["whole"] += 1
            else:
                continue
            if area > best[e]:
                best[e] = area; res[e]["box"] = f"{x - m},{y - m},{w},{h}"
    return res


def with_old(ext, rec, pw, m, out_h=PAGE_H):
    """Put the stored page into the middle of the extension, so that the old page is in it pixel for pixel.
    Returns (share of pixels that were equal before, largest difference of a channel): the two warps differ by
    rounding only, and by more where the stored corners were rounded (hand-set corners of re-shoots)."""
    if not os.path.exists(rec["image"]):
        return None, None
    old = cv2.cvtColor(cv2.imread(rec["image"], cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
    new = ext[m:m + out_h, m:m + pw]
    if old.shape != new.shape:
        raise ValueError(f"{rec['name']}: stored page {old.shape}, rebuilt {new.shape}")
    same = float((old == new).all(2).mean())
    diff = int(np.abs(old.astype(np.int16) - new.astype(np.int16)).max())
    ext[m:m + out_h, m:m + pw] = old
    return same, diff


def kind(side, edge):
    if edge in ("top", "bottom"):
        return edge
    if side in ("S", "M"):
        return "outer"
    return "gutter" if (side == "L") == (edge == "right") else "outer"


def strip(ext, pw, m, edge, keep=190, out_h=PAGE_H):
    """The last `keep` pixels of the old page at an edge with the m new ones, and ticks at the old edge."""
    if edge == "bottom":
        s = ext[m + out_h - keep:, m:m + pw].copy(); at = ("row", keep)
    elif edge == "top":
        s = ext[:m + keep, m:m + pw].copy(); at = ("row", m)
    elif edge == "right":
        s = ext[m:m + out_h, m + pw - keep:].copy(); at = ("col", keep)
    else:
        s = ext[m:m + out_h, :m + keep].copy(); at = ("col", m)
    if at[0] == "row":
        s[at[1], :24] = (220, 0, 0); s[at[1], -24:] = (220, 0, 0)
    else:
        s[:24, at[1]] = (220, 0, 0); s[-24:, at[1]] = (220, 0, 0)
    return s


def _photo_job(args):
    photo, recs, m, strips = args
    cv2.setNumThreads(1)
    rows = []
    rgb0 = load_rgb(photo)
    for rec in recs:
        rgb = np.ascontiguousarray(rgb0[::-1, ::-1]) if rec["rotate180"] else rgb0
        ext, ok, pw = extended(rgb, rec, m)
        same, diff = with_old(ext, rec, pw, m)
        res = measure(ext, ok, pw, m)
        for e in EDGES:
            r = res[e]
            rows.append(dict(name=rec["name"], edge=e, kind=kind(rec["side"], e), same=("-" if same is None else f"{same:.4f}"), diff=("-" if diff is None else diff), frame=r["frame"], paper=r["paper"],
                             pieces=r["pieces"], crossing=r["crossing"], whole=r["whole"], beyond=r["beyond"], at_end=r["at_end"], box=r["box"]))
            if strips and (r["crossing"] > 0 or r["at_end"] > 0):
                os.makedirs(strips, exist_ok=True)
                cv2.imwrite(os.path.join(strips, f"{rec['name']}_{e}.png"), cv2.cvtColor(strip(ext, pw, m, e), cv2.COLOR_RGB2BGR))
    return rows


COLS = ["name", "edge", "kind", "same", "diff", "frame", "paper", "pieces", "crossing", "whole", "beyond", "at_end", "box"]


def cmd_scan(a):
    from multiprocessing import Pool
    recs = records(a.ms)
    if a.only:
        recs = [r for r in recs if r["name"] in set(a.only.split(","))]
    by = {}
    for r in recs:
        by.setdefault(r["photo"], []).append(r)
    jobs = [(p, rs, a.margin, a.strips) for p, rs in sorted(by.items())]
    with Pool(a.jobs) as pool:
        rows = [r for part in pool.map(_photo_job, jobs) for r in part]
    order = {r["name"]: i for i, r in enumerate(recs)}
    rows.sort(key=lambda r: (order[r["name"]], EDGES.index(r["edge"])))
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COLS, delimiter="\t", lineterminator="\n"); w.writeheader(); w.writerows(rows)
    summary(rows)


def summary(rows):
    pages = {r["name"] for r in rows}
    near = {r["name"] for r in rows if r["same"] != "-" and float(r["same"]) >= 0.99}
    print(f"pages {len(pages)}; rebuilt page equal to the stored one in 99% of pixels or more before the stored one was put in: {len(near)}; edges {len(rows)}")
    for k in ("top", "bottom", "outer", "gutter"):
        rs = [r for r in rows if r["kind"] == k]
        fl = [r for r in rs if int(r["crossing"]) > 0]
        print(f"  {k}: {len(rs)} edges, {len(fl)} with a stroke across the edge (pages {len({r['name'] for r in fl})}); "
              f"{sum(int(r['crossing']) == 0 and int(r['at_end']) > 0 for r in rs)} more with one along the end of the paper; "
              f"{sum(int(r['whole']) > 0 for r in rs)} with a stroke wholly beyond the edge on paper")


def load(path):
    return list(csv.DictReader(open(path, encoding="utf-8"), delimiter="\t"))


def cmd_compare(a):
    rows = {(int(r["name"][1:]), r["edge"]): r for r in load(a.table)}
    survey = {r["id"]: (int(r["page"]), r["edge"]) for r in load(a.survey)}
    label = {survey[r["id"]]: r["label"] for r in load(a.review)}
    keys = [k for k in survey.values() if k in rows]
    print(f"edges reviewed by eye {len(survey)}; in our table {len(keys)}")
    for name, flag in (("a stroke across the edge", lambda r: int(r["crossing"]) > 0),
                       ("a stroke across or wholly beyond", lambda r: int(r["crossing"]) > 0 or int(r["whole"]) > 0)):
        fl = [k for k in keys if flag(rows[k])]
        by = {}
        for k in keys:
            by.setdefault(label.get(k, "none"), []).append(k in fl)
        print(f"flag = {name}: {len(fl)} of {len(keys)} edges")
        for lab in ("text", "unsure", "tip", "folio", "none"):
            v = by.get(lab, [])
            print(f"   labelled {lab}: {sum(v)} of {len(v)} flagged")
    queue = sorted(keys, key=lambda k: (-int(rows[k]["crossing"]), k))
    text = [k for k in keys if label.get(k) == "text"]
    ranks = sorted(queue.index(k) + 1 for k in text)
    print("rank of the edges labelled text in the queue by crossing area:", ranks)
    if a.show:
        for k in text:
            r = rows[k]
            print("  ", k, "crossing", r["crossing"], "pieces", r["pieces"], "beyond", r["beyond"], "paper", r["paper"], "frame", r["frame"])


def cmd_strip(a):
    rec = next(r for r in records(a.ms) if r["name"] == a.name)
    rgb = load_rgb(rec["photo"])
    if rec["rotate180"]:
        rgb = np.ascontiguousarray(rgb[::-1, ::-1])
    ext, ok, pw = extended(rgb, rec, a.margin)
    with_old(ext, rec, pw, a.margin)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    cv2.imwrite(a.out, cv2.cvtColor(strip(ext, pw, a.margin, a.edge, a.keep), cv2.COLOR_RGB2BGR))
    print(a.out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("scan"); p.add_argument("ms"); p.add_argument("out"); p.add_argument("--margin", type=int, default=130)
    p.add_argument("--strips"); p.add_argument("--jobs", type=int, default=8); p.add_argument("--only"); p.set_defaults(f=cmd_scan)
    p = sub.add_parser("compare"); p.add_argument("table"); p.add_argument("survey"); p.add_argument("review"); p.add_argument("--show", action="store_true"); p.set_defaults(f=cmd_compare)
    p = sub.add_parser("strip"); p.add_argument("ms"); p.add_argument("name"); p.add_argument("edge", choices=EDGES); p.add_argument("out")
    p.add_argument("--margin", type=int, default=130); p.add_argument("--keep", type=int, default=190); p.set_defaults(f=cmd_strip)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
