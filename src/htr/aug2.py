"""Augmentation for Gabelsberger shorthand lines ("v2").

In this script stroke thickness, the height of a sign, its size class and its position relative to the
preceding sign carry vowels, so these are varied only coherently: the same (or a slowly changing) factor
for neighbouring signs, never a jump inside an outline.  Free variation goes where nothing is coded:
size of the whole line, slant of the whole line, spaces between outlines, slow drift of the baseline,
darkness, clutter at the margins, missing ink.
Evidence and ranges: data/agents/augment/REPORT.md.

All images: uint8 H x W, ink bright on black.  rng: random.Random.
"""
from __future__ import annotations

import random

import cv2
import numpy as np


def _nr(rng):
    return np.random.RandomState(rng.randrange(1 << 30))


def smooth_noise(n, period, nr):
    """smooth random curve of length n, values about -1..1, wavelength about 2 * period"""
    k = max(4, int(np.ceil(n / period)) + 3)
    c = nr.uniform(-1, 1, k).astype(np.float32)[None]
    c = cv2.resize(c, (int(k * period), 1), interpolation=cv2.INTER_CUBIC)[0]
    a = nr.randint(0, max(1, len(c) - n))
    return c[a:a + n] if len(c) >= n else np.resize(c, n)


# ---- single operations (also used one at a time by the sensitivity test) ----
def thickness(img, d):
    """change the stroke width by d px (sub-pixel, d may be negative), keeping the grey profile"""
    if abs(d) < 0.05:
        return img
    up = 4
    I = cv2.resize(img, None, fx=up, fy=up, interpolation=cv2.INTER_LINEAR)
    k = max(1, int(round(abs(d) * up / 2)))
    el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1))
    I = cv2.dilate(I, el) if d > 0 else cv2.erode(I, el)
    return cv2.resize(I, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_AREA)


def affine(img, sx=1.0, sy=1.0, shear=0.0, rot=0.0, ty=0.0):
    """scale, shear (positive: more slanted to the right), rotation in degrees about the centre, vertical shift"""
    h, w = img.shape
    A = np.array([[sx, -shear * sy], [0, sy]], np.float32)
    r = np.radians(rot)
    R = np.array([[np.cos(r), -np.sin(r)], [np.sin(r), np.cos(r)]], np.float32)
    M2 = R @ A
    nw = max(8, int(round(w * sx + abs(shear) * h * sy)))
    t = np.array([nw / 2, h / 2 + ty], np.float32) - M2 @ np.array([w / 2, h / 2], np.float32)
    flags = cv2.INTER_AREA if min(sx, sy) < 0.8 else cv2.INTER_LINEAR
    return cv2.warpAffine(img, np.concatenate([M2, t[:, None]], 1), (nw, h), flags=flags, borderValue=0)


def groups(img, min_gap=8, thr=45):
    """column spans of the outlines: runs of inked columns separated by at least min_gap empty columns"""
    c = np.flatnonzero((img > thr).any(0))
    if len(c) == 0:
        return []
    cut = np.flatnonzero(np.diff(c) > min_gap)
    return list(zip(c[np.r_[0, cut + 1]], c[np.r_[cut, len(c) - 1]] + 1))


def respace(img, new_gap, min_gap=8, max_gap=90):
    """new_gap(gap) -> width of the blank between two outlines; the outlines themselves are not changed"""
    g = groups(img, min_gap)
    if len(g) < 2:
        return img
    parts = [img[:, : g[0][1]]]
    for a, b in zip(g, g[1:]):
        blank = img[:, a[1]:b[0]]
        gap = blank.shape[1]
        n = gap if gap > max_gap else max(min(gap, min_gap), int(round(new_gap(gap))))
        k = min(n, gap) // 2
        parts += [blank[:, :k], np.zeros((img.shape[0], max(0, n - gap)), img.dtype), blank[:, gap - (min(n, gap) - k):], img[:, b[0]:b[1]]]
    parts.append(img[:, g[-1][1]:])
    return np.concatenate(parts, 1)


def displace(img, dx, dy):
    h, w = img.shape
    xx, yy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return cv2.remap(img, xx + dx.astype(np.float32), yy + dy.astype(np.float32), cv2.INTER_LINEAR, borderValue=0)


def neighbour_ink(img, donor, depth, top, rng):
    """the outer `depth` rows of another line's ink at the top (its descenders) or bottom (its ascenders) edge"""
    ys = np.flatnonzero((donor > 60).any(1))
    if len(ys) < 10:
        return img
    h, w = img.shape
    s = donor[max(0, ys[-1] + 1 - depth): ys[-1] + 1] if top else donor[ys[0]: ys[0] + depth]
    x0 = rng.randint(-s.shape[1] // 2, max(1, w - s.shape[1] // 2))        # covers a part of the line, as in the real images
    a, b = max(0, x0), min(w, x0 + s.shape[1])
    if b - a < 4:
        return img
    img = img.copy()
    y = 0 if top else h - s.shape[0]
    img[y:y + s.shape[0], a:b] = np.maximum(img[y:y + s.shape[0], a:b], s[:, a - x0:b - x0])
    return img


# ---- the recommended set ----
DEFAULT = dict(
    p_thick=0.4, thick=0.8,                  # px, one value for the whole line
    size=(0.78, 1.25), aspect=0.08,          # whole line
    shear=0.20, rot=1.2, ty=6.0,
    p_stretch=0.5, stretch=0.15,             # slowly varying local stretch along the writing direction
    p_wave=0.5, wave=3.0, wave_period=170,   # drift of the baseline: slow, so neighbouring signs move together
    p_elastic=0.4, elastic=(2.0, 1.2),       # px (x, y) on a 48 x 32 px grid
    p_gap=0.6, gap=(0.65, 1.6), gap_each=0.2,
    p_blur=0.2, p_noise=0.2, p_fade=0.3,
    p_clutter=0.3, clutter=(5, 14),
    p_bands=0.4,
)


class Augment2:
    """augment2(img, rng, strength).  Keeps the last images it has seen as donors for neighbour ink."""

    def __init__(self, **kw):
        self.c = {**DEFAULT, **kw}
        self.donors = []

    def __call__(self, img, rng: random.Random, strength: float = 1.0):
        c, s, p = self.c, strength, rng.random
        src = img
        nr = _nr(rng)
        if p() < c["p_gap"] * min(1, s):
            f = np.exp(rng.uniform(np.log(c["gap"][0]), np.log(c["gap"][1])) * min(1, s))
            img = respace(img, lambda g: g * f * rng.uniform(1 - c["gap_each"] * s, 1 + c["gap_each"] * s))
        if p() < c["p_thick"] * s:
            img = thickness(img, rng.uniform(-c["thick"], c["thick"]))
        z = np.exp(rng.uniform(np.log(c["size"][0]), np.log(c["size"][1])) * s)
        img = affine(img, z * (1 + s * rng.uniform(-c["aspect"], c["aspect"])), z, s * rng.uniform(-c["shear"], c["shear"]),
                     s * rng.uniform(-c["rot"], c["rot"]), s * rng.uniform(-c["ty"], c["ty"]))
        h, w = img.shape
        dx, dy = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
        if p() < c["p_stretch"] * s and w > 60:
            g = s * c["stretch"] * smooth_noise(w, 60, nr)          # local change of scale; its running sum is the displacement
            d = np.cumsum(g - g.mean())
            dx += d[None]
        if p() < c["p_wave"] * s:
            dy += (s * c["wave"] * smooth_noise(w, c["wave_period"], nr))[None]
        if p() < c["p_elastic"] * s:
            gw = max(2, w // 48)
            for t, a in ((dx, c["elastic"][0]), (dy, c["elastic"][1])):
                t += cv2.resize((nr.uniform(-1, 1, (3, gw)) * a * s).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        if dx.any() or dy.any():
            img = displace(img, dx, dy)
        if p() < c["p_clutter"] * s and self.donors:
            img = neighbour_ink(img, rng.choice(self.donors), rng.randint(*c["clutter"]), rng.random() < 0.4, rng)
        if src.shape[1] > 200:
            self.donors.append(src)
            if len(self.donors) > 32:
                self.donors.pop(rng.randrange(32))
        if p() < c["p_blur"] * s:
            img = cv2.GaussianBlur(img, (0, 0), rng.uniform(0.4, 1.0))
        f = img.astype(np.float32) / 255.0
        f = np.clip(f * rng.uniform(0.75, 1.3), 0, 1) ** rng.uniform(0.7, 1.4)
        if p() < c["p_fade"] * s:                                   # slowly varying darkness along the line, with thin ink breaking up
            f *= np.clip(1 - 0.25 * (1 + smooth_noise(w, 90, nr)), 0.3, 1)[None]
        if p() < c["p_noise"] * s:
            f = f + nr.normal(0, 0.03, f.shape).astype(np.float32)
        if p() < c["p_bands"] * s:
            for _ in range(rng.randint(1, max(1, min(3, w // 250 + 1)))):
                x0 = rng.randrange(max(1, w - 4))
                f[:, x0:x0 + rng.randint(4, 14)] = 0
        return (np.clip(f, 0, 1) * 255).astype(np.uint8)


augment2 = Augment2()
