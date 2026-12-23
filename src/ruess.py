"""Layout analysis of the Ruess dictionary scans (Dr. Ferd. Rueß,
Stenographisches Handwörterbuch nach Gabelsbergers System, 15. Tsd., ca. 1921).

Each scan is one spread (two printed pages).  A printed page is a ruled frame
with two entry groups of 25 rows; each row of a group has three cells:

    | headword (longhand cursive) | outline (Verkehrsschrift) | abbreviation (Redeschrift) |

The table was ruled once and lithographed, so every page shares one template:
five vertical rules (frame, outline|abbr, double rule between groups,
outline|abbr, frame) and a regular row pitch.  We therefore *fit the template*
to each printed page (robust to faint or broken rules) instead of detecting
rules one by one.
"""
from __future__ import annotations

import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

# template, in px at the native 176 dpi scan resolution (measured on scan 6)
RULE_OFF = np.array([0.0, 296.0, 345.0, 640.0, 691.0])   # frame_l, sepA, double, sepB, frame_r
ROW_PITCH = 43.45
N_ROWS = 25


def darkness(gray: np.ndarray) -> np.ndarray:
    bg = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    bg = cv2.GaussianBlur(bg, (0, 0), 10).astype(np.float32)
    return np.clip(1.0 - gray.astype(np.float32) / np.maximum(bg, 1), 0, 1)


def book_rows(rgb: np.ndarray):
    """The book occupies the top part of the A4 scan; the scanner lid below is grey."""
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
    tan = (lab[..., 2] > 138) & (lab[..., 0] > 90)
    ys = np.nonzero(tan.mean(1) > 0.35)[0]
    return (int(ys[0]), int(ys[-1]) + 1) if len(ys) else (0, rgb.shape[0])


def shear(img: np.ndarray, k: float, flags=cv2.INTER_NEAREST) -> np.ndarray:
    """x' = x + k*(y - H/2): small-angle rotation surrogate that keeps rows in place."""
    h, w = img.shape[:2]
    M = np.array([[1, k, -k * h / 2], [0, 1, 0]], np.float32)
    return cv2.warpAffine(img, M, (w, h), flags=flags, borderMode=cv2.BORDER_REPLICATE)


def rotate(img: np.ndarray, k: float, flags=cv2.INTER_CUBIC) -> np.ndarray:
    """True rotation by atan(k) (makes both the vertical rules and the rows axis-parallel)."""
    h, w = img.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), float(np.degrees(np.arctan(k))), 1.0)
    return cv2.warpAffine(img, M, (w, h), flags=flags, borderMode=cv2.BORDER_REPLICATE)


def best_shear(bw: np.ndarray) -> float:
    best = (-1.0, 0.0)
    for k in np.arange(-0.035, 0.0351, 0.001):
        prof = shear(bw, float(k)).mean(0) / 255.0
        prof = np.minimum(prof[45:-45], 0.5)      # ignore page edge / gutter shadow; cap single lines
        score = float((prof ** 2).sum())
        if score > best[0]:
            best = (score, float(k))
    return best[1]


def rule_peaks(bw: np.ndarray, y_first: float, pitch: float):
    """Columns that are inked over (nearly) the full height of many row bands = vertical rules.
    Text strokes never fill a whole row band vertically, so this is far more
    selective than a global column profile and tolerates faint/broken rules."""
    H, W = bw.shape
    f = cv2.dilate((bw > 0).astype(np.uint8), np.ones((1, 3), np.uint8)).astype(np.float32)
    votes = np.zeros(W, np.float32)
    for r in range(N_ROWS):
        ya, yb = int(y_first + (r - 0.5) * pitch), int(y_first + (r + 0.5) * pitch)
        if ya < 0 or yb > H:
            continue
        votes += (f[ya:yb].mean(0) > 0.8)
    sm = cv2.GaussianBlur(votes.reshape(1, -1), (0, 0), 1.2).ravel()
    peaks = [i for i in range(2, W - 2) if sm[i] >= 5 and sm[i] >= sm[i - 1] and sm[i] > sm[i + 1]]
    merged = []
    for i in peaks:
        if merged and i - merged[-1] < 10:
            if sm[i] > sm[merged[-1]]:
                merged[-1] = i
        else:
            merged.append(i)
    return merged, sm


def fit_rules(peaks: list, sm: np.ndarray):
    """Match the 5-rule template to rule peaks (exhaustive 2-point hypotheses)."""
    W = len(sm)
    best = (-1.0, 0.0, 1.0, 0)
    for i in range(len(peaks)):
        for j in range(i + 1, len(peaks)):
            for a in range(5):
                for b in range(a + 1, 5):
                    sc = (peaks[j] - peaks[i]) / (RULE_OFF[b] - RULE_OFF[a])
                    if not 0.93 <= sc <= 1.07:
                        continue
                    t = peaks[i] - sc * RULE_OFF[a]
                    pos = t + sc * RULE_OFF
                    if pos[0] < -5 or pos[-1] > W + 5:
                        continue
                    inl, strength = 0, 0.0
                    for q in pos:
                        dmin = min((abs(pk - q), pk) for pk in peaks)
                        if dmin[0] <= 10:
                            inl += 1
                            strength += float(sm[dmin[1]])
                    key = inl + 0.004 * strength
                    if key > best[0]:
                        best = (key, t, sc, inl)
    key, t, sc, inl = best
    if key < 0:
        return None, 1.0, 0
    xs = []
    for q in t + sc * RULE_OFF:
        dmin = min((abs(pk - q), pk) for pk in peaks)
        xs.append(int(dmin[1]) if dmin[0] <= 14 else int(round(q)))
    return xs, float(sc), int(inl)


def fit_rows(rowp: np.ndarray, s: float):
    """Find the first-row offset of the regular row grid by comb correlation."""
    sm = cv2.GaussianBlur(rowp.reshape(-1, 1).astype(np.float32), (0, 0), 4).ravel()
    H = len(sm)
    best = (-1.0, 0.0, ROW_PITCH * s)
    for p in np.arange(ROW_PITCH * s * 0.985, ROW_PITCH * s * 1.0151, 0.05):
        span = p * (N_ROWS - 1)
        for y in np.arange(20, H - span - 5, 1.0):
            idx = (y + p * np.arange(N_ROWS)).astype(int)
            sc = float(sm[idx].sum())
            if sc > best[0]:
                best = (sc, float(y), float(p))
    return best[1], best[2]


def analyse_page(rgb: np.ndarray):
    """rgb: one printed page (half spread), roughly cropped."""
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    d = darkness(gray)
    bw = (d > 0.14).astype(np.uint8) * 255
    vr = cv2.morphologyEx(bw, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, 21)))
    k = best_shear(cv2.dilate(vr, np.ones((1, 3), np.uint8)))
    rgb = rotate(rgb, k, cv2.INTER_CUBIC)
    d = darkness(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY))
    bw = (d > 0.14).astype(np.uint8) * 255
    H, W = bw.shape
    hr = cv2.morphologyEx(bw, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (41, 1)))
    hr = cv2.dilate(hr, np.ones((5, 1), np.uint8))
    # row grid from the text-ink profile (frame lines removed, page margins ignored)
    txt = bw.copy()
    txt[hr > 0] = 0
    rowp = (txt[:, int(0.2 * W):int(0.8 * W)] > 0).mean(1)
    rowp[: int(0.04 * H)] = 0
    rowp[int(0.96 * H):] = 0
    y_comb, pitch = fit_rows(rowp, 1.0)
    # top and bottom frame lines are 26 row pitches apart: search them as a pair
    rowp_h = hr.mean(1) / 255.0
    rowp_h[:12] = 0; rowp_h[H - 12:] = 0
    fh = 26 * pitch
    bestp = (0.0, None, None)
    for y in range(12, int(0.3 * H)):
        yb_ = int(round(y + fh))
        if yb_ + 8 >= H:
            continue
        v = rowp_h[y] + rowp_h[yb_ - 7:yb_ + 8].max()
        if v > bestp[0]:
            bestp = (float(v), y, yb_ - 7 + int(np.argmax(rowp_h[yb_ - 7:yb_ + 8])))
    ytop, ybot = (bestp[1], bestp[2]) if bestp[0] > 0.5 else (None, None)
    y_first = y_comb
    if ytop is not None:
        expect = ytop + 0.92 * pitch
        y_first = y_comb - round((y_comb - expect) / pitch) * pitch
    while y_first > 153:
        y_first -= pitch
    while y_first < 110:
        y_first += pitch
    peaks, votes = rule_peaks(bw, y_first, pitch)
    xs, s, inl = fit_rules(peaks, votes)
    if xs is None:
        xs = [int(v) for v in (0.12 * W + RULE_OFF)]
    ink = txt.copy()
    for x in peaks:
        ink[:, max(0, x - 3):x + 4] = 0
    for x in xs:
        ink[:, max(0, x - 3):x + 4] = 0
    ink[:, max(0, xs[2] - 7):xs[2] + 8] = 0
    return dict(shear=k, scale=s, rule_score=inl, rules=[int(x) for x in xs], peaks=[int(x) for x in peaks],
                ytop=ytop, ybot=ybot, y_first=float(y_first), pitch=pitch), rgb, d, ink


def cut_rows(lay: dict, ink: np.ndarray):
    """Per group and row: vertical band and the headword|outline split column."""
    xs = lay["rules"]
    groups = [dict(x0=xs[0] + 5, x1=xs[1] - 4, ax0=xs[1] + 5, ax1=xs[2] - 8),
              dict(x0=xs[2] + 8, x1=xs[3] - 4, ax0=xs[3] + 5, ax1=xs[4] - 4)]
    p = lay["pitch"]
    for g in groups:
        zone = ink[:, g["x0"]:g["x1"]]
        W = zone.shape[1]
        y_a, y_b = int(lay["y_first"] - 0.5 * p), int(lay["y_first"] + (N_ROWS - 0.5) * p)
        colp = cv2.GaussianBlur((zone[y_a:y_b] > 0).sum(0).astype(np.float32).reshape(1, -1), (0, 0), 6).ravel()
        lo, hi = int(0.45 * W), int(W - 28)
        g["bprior"] = lo + int(np.argmin(colp[lo:hi]))
        rows = []
        for r in range(N_ROWS):
            yc = lay["y_first"] + r * p
            ra, rb = int(round(yc - 0.5 * p)), int(round(yc + 0.5 * p))
            band = zone[max(0, ra):rb]
            cols = band.sum(0) > 0
            gaps, st = [], None
            for x in range(W):
                if not cols[x]:
                    if st is None:
                        st = x
                elif st is not None:
                    gaps.append((st, x)); st = None
            if st is not None:
                gaps.append((st, W))
            cand = [(a, b) for a, b in gaps if b - a >= 12 and a > 15 and b < W - 6]
            if cand:
                a, b = min(cand, key=lambda ab: abs((ab[0] + ab[1]) / 2 - g["bprior"]) - 0.35 * (ab[1] - ab[0]))
                split = (a + b) // 2
            else:
                split = g["bprior"]
            hw_ink = int((band[:, :split] > 0).sum())
            ol_ink = int((band[:, split:] > 0).sum())
            rows.append(dict(r=r, ya=ra, yb=rb, split=int(split + g["x0"]), hw_ink=hw_ink, ol_ink=ol_ink))
        g["rows"] = rows
    return groups


def process_scan(n: int, root: str = "/project", debug: bool = True):
    rgb0 = np.asarray(Image.open(f"{root}/data/ruess/scans/s{n:03d}.png").convert("RGB"))
    ya, yb = book_rows(rgb0)
    rgb0 = rgb0[ya:yb]
    H, W = rgb0.shape[:2]
    out = []
    for side, (a, b) in (("L", (0, int(0.53 * W))), ("R", (int(0.47 * W), W))):
        lay, rgb, d, ink = analyse_page(rgb0[:, a:b])
        lay.update(scan=n, side=side, xoff=a, yoff=ya)
        lay["groups"] = cut_rows(lay, ink)
        out.append(lay)
        os.makedirs(f"{root}/data/ruess/pages", exist_ok=True)
        Image.fromarray(rgb).save(f"{root}/data/ruess/pages/s{n:03d}{side}.png")
        Image.fromarray((np.clip(d, 0, 1) * 255).astype(np.uint8)).save(f"{root}/data/ruess/pages/s{n:03d}{side}_d.png")
        if debug:
            vis = rgb.copy()
            for x in lay["rules"]:
                cv2.line(vis, (x, 0), (x, vis.shape[0]), (0, 0, 255), 1)
            for g in lay["groups"]:
                for r in g["rows"]:
                    cv2.line(vis, (g["x0"], r["ya"]), (g["x1"], r["ya"]), (0, 170, 0), 1)
                    cv2.line(vis, (r["split"], r["ya"] + 4), (r["split"], r["yb"] - 4), (255, 0, 0), 2)
            os.makedirs(f"{root}/data/ruess/debug", exist_ok=True)
            Image.fromarray(vis).save(f"{root}/data/ruess/debug/s{n:03d}{side}.jpg", quality=80)
    return out


if __name__ == "__main__":
    from multiprocessing import Pool
    scans = [int(a) for a in sys.argv[1:]] or list(range(5, 156))
    with Pool(min(16, len(scans))) as pool:
        res = pool.map(process_scan, scans)
    flat = [l for r in res for l in r]
    if len(scans) > 20:
        json.dump(flat, open("/project/data/ruess/layout.json", "w"))
    for l in flat:
        print(l["scan"], l["side"], "shear %.3f scale %.3f inl %d" % (l["shear"], l["scale"], l["rule_score"]),
              "rules", l["rules"], "ytop", l["ytop"], "ybot", l["ybot"], "y1 %.0f p %.2f" % (l["y_first"], l["pitch"]))
