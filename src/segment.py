"""Layout analysis for the Bernays manuscript pages: ink -> connected
components -> text lines -> tokens (word-level groups of components).

The method is deliberately classical and parameter-light (no training data
needed), so it can be re-run on any other page photographed the same way:

* lines are found as ridges of an anisotropically blurred ink map
  (wide horizontally, narrow vertically);
* connected components are assigned to the line ridge they overlap most;
* line fragments lying side by side on the same baseline are merged;
* inside a line, components are grouped into tokens by horizontal gaps.

All geometry is in rectified-page pixel coordinates.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import cv2
import numpy as np

from ink import darkness, ink_mask


@dataclass
class Token:
    x0: int
    y0: int
    x1: int
    y1: int
    cc: list = field(default_factory=list)  # component ids

    @property
    def w(self):
        return self.x1 - self.x0

    @property
    def h(self):
        return self.y1 - self.y0


@dataclass
class Line:
    x0: int
    y0: int
    x1: int
    y1: int
    yc: float                 # ink-weighted centre row
    cc: list
    tokens: list


def clean_mask(m: np.ndarray, margin: int = 12) -> np.ndarray:
    """Drop components that touch the page border (edge shadows, neighbouring leaf)."""
    m = m.copy()
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    H, W = m.shape
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if x <= margin or y <= margin or x + w >= W - margin or y + h >= H - margin:
            # only remove if it is elongated along the border (shadow), not a real stroke
            if w > 0.2 * W or h > 0.2 * H or a < 40 or (y <= margin and h < 60) or (x <= margin and w < 40) \
                    or (x + w >= W - margin and w < 40) or (y + h >= H - margin and h < 60):
                m[lab == i] = 0
    return m


def components(m: np.ndarray, min_area: int = 5):
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, connectivity=8)
    keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= min_area]
    return lab, st, cen, keep


def text_scale(st: np.ndarray, keep: list) -> float:
    """Typical height of a substantial stroke group (px)."""
    hs = np.array([st[i, cv2.CC_STAT_HEIGHT] for i in keep if st[i, cv2.CC_STAT_AREA] > 60])
    return float(np.median(hs)) if len(hs) else 40.0


def ridge_lines(m: np.ndarray, scale: float):
    """Text-line centre curves as ridges of an anisotropically blurred ink map.

    Returns (labels, n): an int32 image where pixels on the ridge of line k
    carry label k (1..n), 0 elsewhere.
    """
    f = (m > 0).astype(np.float32)
    blur = cv2.GaussianBlur(f, (0, 0), sigmaX=2.2 * scale, sigmaY=0.45 * scale)
    # non-maximum suppression along y
    win = int(round(1.1 * scale)) | 1
    mx = cv2.dilate(blur, np.ones((win, 1), np.uint8))
    ridge = ((blur >= mx - 1e-7) & (blur > 0.02)).astype(np.uint8)
    # connect ridge pixels of neighbouring columns (the ridge moves < 1px per column)
    ridge = cv2.dilate(ridge, cv2.getStructuringElement(cv2.MORPH_RECT, (5, 3)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(ridge, connectivity=8)
    out = np.zeros_like(lab)
    k = 0
    for i in range(1, n):
        if st[i, cv2.CC_STAT_WIDTH] < 0.8 * scale:
            continue
        k += 1
        out[lab == i] = k
    return out, k, blur


def find_lines(m: np.ndarray, lab, st, cen, keep, scale: float) -> list[Line]:
    H, W = m.shape
    rl, nr, _ = ridge_lines(m, scale)
    # ridge y per column for each ridge: ry[k][x] = mean y or nan
    ys, xs = np.nonzero(rl)
    ks = rl[ys, xs]
    ry = np.full((nr + 1, W), np.nan, np.float32)
    cnt = np.zeros((nr + 1, W), np.float32)
    acc = np.zeros((nr + 1, W), np.float32)
    np.add.at(acc, (ks, xs), ys)
    np.add.at(cnt, (ks, xs), 1)
    ok = cnt > 0
    ry[ok] = acc[ok] / cnt[ok]
    groups: dict[int, list] = {}
    for i in keep:
        x, y, w, h, a = st[i]
        cy = cen[i][1]
        # candidate ridges: those present in the component's column range (slightly widened)
        xa, xb = max(0, x - int(0.5 * scale)), min(W, x + w + int(0.5 * scale))
        seg = ry[1:, xa:xb]
        present = ~np.isnan(seg)
        if not present.any():
            xa, xb = max(0, x - int(4 * scale)), min(W, x + w + int(4 * scale))
            seg = ry[1:, xa:xb]
            present = ~np.isnan(seg)
            if not present.any():
                continue
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            my = np.nanmean(np.where(present, seg, np.nan), axis=1)
        dist = np.abs(my - cy)
        # tall components (long descenders / brackets) belong to the ridge passing through them
        k = int(np.nanargmin(dist)) + 1
        if dist[k - 1] > 2.0 * scale:
            continue
        groups.setdefault(k, []).append(i)
    lines = [_mk_line(ids, st, cen) for ids in groups.values()]
    lines = [L for L in lines if sum(st[i, cv2.CC_STAT_AREA] for i in L.cc) >= 60]
    # merge fragments of one row that the ridge tracker split.  Lines drift up
    # or down across the page, so compare the *facing ends* of two fragments
    # rather than their global centres.
    def end_y(L, side):
        ids = sorted(L.cc, key=lambda i: st[i, 0])
        big = [i for i in ids if st[i, 4] >= 30] or ids
        span = 4.0 * scale
        if side == "r":
            sel = [i for i in big if st[i, 0] + st[i, 2] >= L.x1 - span]
        else:
            sel = [i for i in big if st[i, 0] <= L.x0 + span]
        a = np.array([st[i, 4] for i in sel], np.float64)
        return float((np.array([cen[i][1] for i in sel]) * a).sum() / a.sum())

    merged = True
    while merged:
        merged = False
        lines.sort(key=lambda L: (L.x0, L.yc))
        best = None
        for a in range(len(lines)):
            for b in range(len(lines)):
                if a == b:
                    continue
                A, B = lines[a], lines[b]
                gapx = B.x0 - A.x1
                if gapx < -0.6 * scale or gapx > 14 * scale:   # B must start right of A's end
                    continue
                dy = abs(end_y(A, "r") - end_y(B, "l"))
                if dy < 0.75 * scale:
                    cost = dy + 0.05 * max(gapx, 0)
                    if best is None or cost < best[0]:
                        best = (cost, a, b)
        if best:
            _, a, b = best
            lines[a] = _mk_line(lines[a].cc + lines[b].cc, st, cen)
            del lines[b]
            merged = True
    lines.sort(key=lambda L: L.yc)
    return lines


def _mk_line(ids, st, cen) -> Line:
    xs0 = [st[i, 0] for i in ids]; ys0 = [st[i, 1] for i in ids]
    xs1 = [st[i, 0] + st[i, 2] for i in ids]; ys1 = [st[i, 1] + st[i, 3] for i in ids]
    a = np.array([st[i, 4] for i in ids], np.float64)
    yc = float((np.array([cen[i][1] for i in ids]) * a).sum() / a.sum())
    return Line(int(min(xs0)), int(min(ys0)), int(max(xs1)), int(max(ys1)), yc, list(ids), [])


def tokenize(line: Line, st, scale: float, gap_frac: float = 0.32) -> list[Token]:
    """Group the line's components into tokens: a new token starts where the
    horizontal white gap between the ink so far and the next component exceeds
    gap_frac * scale."""
    ids = sorted(line.cc, key=lambda i: st[i, 0])
    toks: list[Token] = []
    gap = gap_frac * scale
    for i in ids:
        x, y, w, h, _ = st[i]
        if toks and x - toks[-1].x1 <= gap:
            t = toks[-1]
            t.x1 = max(t.x1, x + w); t.y0 = min(t.y0, y); t.y1 = max(t.y1, y + h); t.cc.append(i)
        else:
            toks.append(Token(int(x), int(y), int(x + w), int(y + h), [i]))
    return toks


def segment_page(rgb: np.ndarray):
    d = darkness(rgb)
    m = clean_mask(ink_mask(d))
    lab, st, cen, keep = components(m)
    scale = text_scale(st, keep)
    lines = find_lines(m, lab, st, cen, keep, scale)
    for L in lines:
        L.tokens = tokenize(L, st, scale)
    return dict(mask=m, darkness=d, lab=lab, stats=st, scale=scale, lines=lines)


def draw(rgb: np.ndarray, seg: dict) -> np.ndarray:
    vis = rgb.copy()
    cols = [(220, 30, 30), (30, 140, 30), (30, 30, 220), (200, 120, 0), (150, 0, 150), (0, 150, 150)]
    for k, L in enumerate(seg["lines"]):
        c = cols[k % len(cols)]
        cv2.rectangle(vis, (L.x0 - 4, L.y0 - 4), (L.x1 + 4, L.y1 + 4), c, 2)
        cv2.putText(vis, str(k), (max(0, L.x0 - 70), int(L.yc) + 12), cv2.FONT_HERSHEY_SIMPLEX, 1.1, c, 3)
        for t in L.tokens:
            cv2.line(vis, (t.x0, t.y1 + 5), (t.x1, t.y1 + 5), c, 3)
    return vis


if __name__ == "__main__":
    import sys
    from PIL import Image
    for p in sys.argv[1:]:
        p = int(p)
        rgb = np.asarray(Image.open(f"/project/data/pages/p{p:03d}.png").convert("RGB"))
        seg = segment_page(rgb)
        print(p, "scale", round(seg["scale"], 1), "lines", len(seg["lines"]),
              "tokens", sum(len(L.tokens) for L in seg["lines"]))
        v = draw(rgb, seg)
        Image.fromarray(v).resize((v.shape[1] // 2, v.shape[0] // 2)).save(f"/project/data/preview/seg_p{p:03d}.jpg", quality=80)
