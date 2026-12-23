"""Synthetic shorthand lines composed from Ruess dictionary outlines.

Purpose: give the CTC recogniser unlimited line-level examples with exact
text, so that it learns to segment a line into outlines and to map outline
shapes to letters before it sees the few hundred real manuscript lines.
The lines are random word sequences (no language structure is taught here:
that is the language model's job).

Geometry follows the manuscript line images: height 96, text scale 30 px,
ink bright on black.
"""
from __future__ import annotations

import json
import random

import cv2
import numpy as np
import torch
from torch.utils.data import Dataset

from htr.charset import encode, normalize
from htr.data import augment

LINE_H = 96


class SynthLines(Dataset):
    def __init__(self, jsonl="/project/data/ruess/train.jsonl", grades="AB", n=20000, seed=0, max_w=1400,
                 ab_prob=0.35, words=(1, 12), aug=1.0, freq=None):
        recs = [json.loads(l) for l in open(jsonl, encoding="utf-8")]
        recs = [r for r in recs if r["grade"] in grades and 10 <= r["w"] <= 420 and normalize(r["text"])]
        self.by_word = {}
        for r in recs:
            self.by_word.setdefault(normalize(r["text"]), {}).setdefault(r["kind"], []).append(r)
        self.words = sorted(self.by_word)
        # sampling weights: sqrt of general frequency (so that common words are seen often but rare ones too)
        if freq:
            w = np.array([np.sqrt(freq.get(x.replace(" ", ""), 0.0) + 2e-7) for x in self.words])
        else:
            w = np.ones(len(self.words))
        self.p = w / w.sum()
        self.n, self.seed, self.max_w, self.ab_prob, self.nw, self.aug = n, seed, max_w, ab_prob, words, aug
        self.cache = {}

    def __len__(self):
        return self.n

    def _img(self, path):
        im = self.cache.get(path)
        if im is None:
            im = cv2.imread(path, 0)
            if len(self.cache) < 30000:
                self.cache[path] = im
        return im

    def make(self, rng: random.Random, nprng: np.random.RandomState):
        k = rng.randint(*self.nw)
        ws = nprng.choice(len(self.words), size=k, p=self.p)
        canvas = np.zeros((LINE_H, self.max_w), np.float32)
        x = rng.randint(2, 12)
        texts = []
        base_shift = rng.uniform(-4, 4)
        slope = rng.uniform(-0.012, 0.012)
        thick = rng.random()
        for wi in ws:
            word = self.words[wi]
            kinds = self.by_word[word]
            kind = "ab" if ("ab" in kinds and (rng.random() < self.ab_prob or "ol" not in kinds)) else "ol"
            if kind not in kinds:
                kind = next(iter(kinds))
            r = rng.choice(kinds[kind])
            im = self._img(r["img"])
            if im is None:
                continue
            # per-word jitter: scale, shear
            s = rng.uniform(0.8, 1.15)
            sh = rng.uniform(-0.15, 0.15)
            h, w = im.shape
            nw = int(w * s + abs(sh) * h) + 2
            M = np.array([[s, sh * s, max(0.0, -sh * s * h)], [0, s, (1 - s) * h / 2]], np.float32)
            wim = cv2.warpAffine(im, M, (nw, h), flags=cv2.INTER_LINEAR, borderValue=0)
            cols = np.nonzero(wim.max(0) > 30)[0]
            if len(cols) == 0:
                continue
            wim = wim[:, cols[0]:cols[-1] + 1]
            nw = wim.shape[1]
            if x + nw + 4 > self.max_w:
                break
            dy = int(round(float(np.clip(r.get("dy", 0.0), -14, 14)) * 0.8 + base_shift + slope * x + rng.uniform(-2.5, 2.5)))
            a0, a1 = max(0, dy), min(LINE_H, LINE_H + dy)
            canvas[a0:a1, x:x + nw] = np.maximum(canvas[a0:a1, x:x + nw], wim[a0 - dy:a1 - dy].astype(np.float32))
            texts.append(word)
            x += nw + int(rng.uniform(8, 38) if rng.random() > 0.15 else rng.uniform(30, 70))
        if not texts:
            return self.make(rng, nprng)
        img = canvas[:, : min(self.max_w, x + 4)].astype(np.uint8)
        img[img < 45] = 0          # faint paper specks of the dictionary scans
        # pen: the manuscript strokes are thicker and softer than the lithographed dictionary
        if thick < 0.7:
            img = cv2.dilate(img, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
        if thick < 0.25:
            img = cv2.dilate(img, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
        img = cv2.GaussianBlur(img, (0, 0), rng.uniform(0.5, 1.0))
        img = np.clip(img.astype(np.float32) * rng.uniform(1.0, 1.5), 0, 255).astype(np.uint8)
        return img, " ".join(texts)

    def __getitem__(self, i):
        rng = random.Random((self.seed * 1000003 + i) ^ random.getrandbits(30))
        nprng = np.random.RandomState(rng.randrange(1 << 30))
        img, text = self.make(rng, nprng)
        if self.aug > 0:
            img = augment(img, rng, self.aug * 0.7)
        x = torch.from_numpy(img.astype(np.float32) / 255.0)[None]
        y = torch.tensor(encode(text), dtype=torch.long)
        return x, y, -1


class SynthBatches(torch.utils.data.IterableDataset):
    """Endless stream of collated synthetic batches; all lines of a batch have a similar
    number of words (little padding)."""

    def __init__(self, bs=24, seed=0, max_px=24 * 1300, **kw):
        self.bs, self.seed, self.max_px, self.kw = bs, seed, max_px, kw
        self.ds = None

    def __iter__(self):
        from htr.data import collate
        info = torch.utils.data.get_worker_info()
        wid = info.id if info else 0
        if self.ds is None:
            self.ds = SynthLines(seed=self.seed * 97 + wid, **self.kw)
        rng = random.Random(self.seed * 7919 + wid)
        nprng = np.random.RandomState(self.seed * 31 + wid)
        lo, hi = self.ds.nw
        while True:
            k = rng.randint(lo, hi)
            self.ds.nw = (max(lo, k - 1), min(hi, k + 1))
            items = []
            for _ in range(self.bs):
                img, text = self.ds.make(rng, nprng)
                if self.ds.aug > 0:
                    img = augment(img, rng, self.ds.aug * 0.7)
                items.append((torch.from_numpy(img.astype(np.float32) / 255.0)[None], torch.tensor(encode(text), dtype=torch.long), -1))
            self.ds.nw = (lo, hi)
            W = max(x.shape[2] for x, _, _ in items)
            n = max(4, min(self.bs, self.max_px // max(W, 1)))
            yield collate(items[:n])
