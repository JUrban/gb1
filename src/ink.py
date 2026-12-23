"""Ink extraction for blue-black ink on cream paper with show-through.

`darkness(rgb)` returns a float map in [0,1]: 0 = paper, 1 = full ink.  The
paper level is estimated locally (large-kernel morphological closing followed
by blurring), so uneven lighting and folds are divided out.  Show-through from
the verso is much fainter than recto ink; `ink_mask` thresholds between them
with hysteresis so that thin hairlines attached to strong strokes survive.
"""
import cv2
import numpy as np


def darkness(rgb: np.ndarray) -> np.ndarray:
    # the red channel gives the best ink/paper contrast for blue ink on yellowish paper
    r = rgb[..., 0].astype(np.float32)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))
    bg = cv2.morphologyEx(cv2.resize(r, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA),
                          cv2.MORPH_CLOSE, k)
    bg = cv2.GaussianBlur(bg, (0, 0), 8)
    bg = cv2.resize(bg, (r.shape[1], r.shape[0]), interpolation=cv2.INTER_LINEAR)
    d = 1.0 - r / np.maximum(bg, 1.0)
    return np.clip(d, 0, 1)


def ink_mask(d: np.ndarray, hi: float | None = None, lo_frac: float = 0.55) -> np.ndarray:
    """Hysteresis threshold on the darkness map.  `hi` defaults to an Otsu
    threshold computed on clearly non-paper pixels."""
    if hi is None:
        v = (d[d > 0.08] * 255).astype(np.uint8)
        if v.size < 100:
            return np.zeros(d.shape, np.uint8)
        t, _ = cv2.threshold(v.reshape(-1, 1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        hi = t / 255.0
    strong = (d > hi).astype(np.uint8)
    weak = (d > hi * lo_frac).astype(np.uint8)
    n, lab = cv2.connectedComponents(weak, connectivity=8)
    keep = np.zeros(n, bool)
    keep[np.unique(lab[strong > 0])] = True
    keep[0] = False
    return keep[lab].astype(np.uint8) * 255
