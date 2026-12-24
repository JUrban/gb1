"""Datasets and augmentation for line recognition."""
from __future__ import annotations

import json
import os
import random
import sys

import cv2
import numpy as np
import torch
from torch.utils.data import Dataset, Sampler

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alignfmt import load as load_align, block_of, line_text, ROOT  # noqa: E402
from htr.charset import fix_typos, encode, normalize  # noqa: E402

LINE_H = 96

# page-level split (fixed on 2026-12-23, before any model was trained)
TEST_PAGES = [25, 45, 64, 85, 91, 113]
DEV_PAGES = [30, 53, 89, 118]


def bernays_items(pages=None, include_approx=True, include_formula_only=True, auto_dir=None, auto_min_score=None, hand_dir="align"):
    """Aligned lines of the Bernays manuscript as dicts(img, text, page, line, approx, auto).

    Hand alignments (annotations/align) are always preferred.  With auto_dir
    (e.g. "align_auto") pages without a hand alignment are taken from the
    automatic alignment; auto_min_score drops automatic lines whose score per
    character is below the threshold."""
    items = []
    hand_pages = {int(f[1:4]) for f in os.listdir(os.path.join(ROOT, "annotations", hand_dir)) if f.startswith("p") and f.endswith(".txt")}
    sources = [(hand_dir, p) for p in sorted(hand_pages)]
    if auto_dir:
        adir = os.path.join(ROOT, "annotations", auto_dir)
        if os.path.isdir(adir):
            for f in sorted(os.listdir(adir)):
                if f.startswith("p") and f.endswith(".txt") and int(f[1:4]) not in hand_pages:
                    sources.append((auto_dir, int(f[1:4])))
    for sub, page in sources:
        if pages is not None and page not in pages:
            continue
        al = load_align(page, sub)
        b = block_of(page)
        auto = sub != hand_dir
        for lid, a in al.items():
            img = os.path.join(ROOT, f"data/lines/p{page:03d}/l{lid:02d}.png")
            if not os.path.exists(img):
                continue
            if isinstance(a["spec"], list):
                txt = fix_typos(normalize(line_text(b, a["spec"])))
                if not txt:
                    continue
                if a["approx"] and not include_approx:
                    continue
                if auto and auto_min_score is not None and a.get("score", 0.0) < auto_min_score:
                    continue
                items.append(dict(img=img, text=txt, page=page, line=lid, approx=a["approx"] or auto, auto=auto, score=a.get("score")))
            elif a["spec"] == "F" and include_formula_only and not auto:
                items.append(dict(img=img, text="¤", page=page, line=lid, approx=True, auto=False, score=None))
    return items


def augment(img: np.ndarray, rng: random.Random, strength: float = 1.0) -> np.ndarray:
    """img: uint8 HxW, ink bright on black."""
    h, w = img.shape
    s = strength
    # stroke thickness
    r = rng.random()
    if r < 0.25 * s:
        img = cv2.dilate(img, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    elif r < 0.40 * s:
        img = cv2.erode(img, cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3)))
    # affine: scale, anisotropic stretch, shear, rotation, shift
    sc = 1 + s * rng.uniform(-0.13, 0.13)
    sx = sc * (1 + s * rng.uniform(-0.10, 0.10))
    sy = sc
    sh = s * rng.uniform(-0.18, 0.18)
    rot = np.radians(s * rng.uniform(-1.5, 1.5))
    ty = s * rng.uniform(-5, 5)
    A = np.array([[sx, sh * sy], [0, sy]], np.float32)
    R = np.array([[np.cos(rot), -np.sin(rot)], [np.sin(rot), np.cos(rot)]], np.float32)
    M2 = R @ A
    nw = max(8, int(round(w * sx + abs(sh) * h)))
    cx, cy = w / 2, h / 2
    t = np.array([nw / 2, h / 2 + ty], np.float32) - M2 @ np.array([cx, cy], np.float32)
    M = np.concatenate([M2, t[:, None]], 1)
    img = cv2.warpAffine(img, M, (nw, h), flags=cv2.INTER_LINEAR, borderValue=0)
    # elastic distortion (smooth random displacement)
    if rng.random() < 0.5 * s:
        gh, gw = 4, max(2, nw // 48)
        dx = (np.random.RandomState(rng.randrange(1 << 30)).uniform(-1, 1, (gh, gw)) * 3.0 * s).astype(np.float32)
        dy = (np.random.RandomState(rng.randrange(1 << 30)).uniform(-1, 1, (gh, gw)) * 2.5 * s).astype(np.float32)
        dx = cv2.resize(dx, (nw, h), interpolation=cv2.INTER_CUBIC)
        dy = cv2.resize(dy, (nw, h), interpolation=cv2.INTER_CUBIC)
        xx, yy = np.meshgrid(np.arange(nw, dtype=np.float32), np.arange(h, dtype=np.float32))
        img = cv2.remap(img, xx + dx, yy + dy, cv2.INTER_LINEAR, borderValue=0)
    # blur / contrast / noise
    if rng.random() < 0.3 * s:
        img = cv2.GaussianBlur(img, (0, 0), rng.uniform(0.4, 1.1))
    f = img.astype(np.float32) / 255.0
    f = np.clip(f * rng.uniform(0.75, 1.3), 0, 1) ** rng.uniform(0.7, 1.4)
    if rng.random() < 0.3 * s:
        f = f + np.random.RandomState(rng.randrange(1 << 30)).normal(0, 0.03, f.shape).astype(np.float32)
    # erase narrow vertical bands (parts of outlines, never a whole word): only for strength > 0.5,
    # so that runs made with the earlier default are reproducible
    if s > 0.5 and rng.random() < 0.5 * s:
        for _ in range(rng.randint(1, 3)):
            x0 = rng.randrange(max(1, nw - 4))
            f[:, x0:x0 + rng.randint(4, 14)] = 0
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)


class LineSet(Dataset):
    def __init__(self, items, train: bool, aug_strength: float = 1.0, seed: int = 0, aug_set: int = 1):
        self.items = items
        self.train = train
        self.aug = aug_strength
        self.aug_set, self.epoch, self.seed = aug_set, 0, seed      # aug_set 2: htr/aug2.py; set .epoch before each epoch
        self.rng = random.Random(seed)
        self.cache = {}

    def __len__(self):
        return len(self.items)

    def load(self, it):
        if "arr" in it:
            return it["arr"]
        p = it["img"]
        if p not in self.cache:
            self.cache[p] = cv2.imread(p, 0)
        return self.cache[p]

    def __getitem__(self, i):
        it = self.items[i]
        img = self.load(it)
        if self.train and self.aug > 0:
            if self.aug_set == 2:
                from htr.aug2 import augment2
                # epoch and worker enter the seed: the workers are forked anew every epoch with the same state
                info = torch.utils.data.get_worker_info()
                key = (self.seed, self.epoch, info.id if info else 0, self.rng.randrange(1 << 30), i)
                img = augment2(img, random.Random(hash(key)), self.aug)
            else:
                img = augment(img, random.Random(self.rng.randrange(1 << 30) ^ (i * 7919)), self.aug)
        x = torch.from_numpy(img.astype(np.float32) / 255.0)[None]
        y = torch.tensor(encode(it["text"]), dtype=torch.long)
        return x, y, i


def collate(batch):
    xs, ys, idx = zip(*batch)
    W = max(x.shape[2] for x in xs)
    W = (W + 15) // 16 * 16
    X = torch.zeros(len(xs), 1, LINE_H, W)
    for k, x in enumerate(xs):
        X[k, :, :, : x.shape[2]] = x
    xl = torch.tensor([x.shape[2] for x in xs])
    yl = torch.tensor([len(y) for y in ys])
    Y = torch.cat(ys)
    return X, xl, Y, yl, torch.tensor(idx)


class BucketSampler(Sampler):
    """Batches of similar width (less padding), shuffled."""

    def __init__(self, widths, batch_size, shuffle=True, seed=0, max_px=None):
        self.widths, self.bs, self.shuffle = widths, batch_size, shuffle
        self.rng = random.Random(seed)
        self.max_px = max_px

    def __iter__(self):
        idx = list(range(len(self.widths)))
        if self.shuffle:
            self.rng.shuffle(idx)
            chunks = [idx[i:i + self.bs * 20] for i in range(0, len(idx), self.bs * 20)]
            idx = [j for c in chunks for j in sorted(c, key=lambda k: self.widths[k])]
        else:
            idx.sort(key=lambda k: self.widths[k])
        batches, cur, mw = [], [], 0
        for j in idx:
            w = self.widths[j]
            if cur and (len(cur) >= self.bs or (self.max_px and max(mw, w) * (len(cur) + 1) > self.max_px)):
                batches.append(cur); cur, mw = [], 0
            cur.append(j); mw = max(mw, w)
        if cur:
            batches.append(cur)
        if self.shuffle:
            self.rng.shuffle(batches)
        return iter(batches)

    def __len__(self):
        return (len(self.widths) + self.bs - 1) // self.bs
