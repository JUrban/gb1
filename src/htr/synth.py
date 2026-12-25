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

import json, re
import random

import cv2
import numpy as np
import torch
from torch.utils.data import Dataset

from htr.charset import encode, fix_typos, normalize
from htr.data import augment
from htr.aug2 import augment2, thickness

LINE_H = 96


class SynthLines(Dataset):
    def __init__(self, jsonl="/project/data/ruess/train.jsonl", grades="AB", n=20000, seed=0, max_w=1400,
                 ab_prob=0.35, words=(1, 12), aug=1.0, freq=None, max_word_w=420, thick_p=(0.7, 0.25), geom=1):
        self.geom = geom                # 2: size and slant vary per line, only slightly per word; see data/agents/augment/REPORT.md
        recs = [json.loads(l) for l in open(jsonl, encoding="utf-8")]
        recs = [r for r in recs if r["grade"] in grades and 10 <= r["w"] <= max_word_w and normalize(r["text"])]
        self.thick_p = thick_p          # chances of one / two dilations (outlines already at manuscript size need less)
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
        if self.geom == 2:
            line_s, line_sh = rng.uniform(0.88, 1.12), rng.uniform(-0.1, 0.1)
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
            if self.geom == 2:
                s, sh = line_s * rng.uniform(0.93, 1.07), line_sh + rng.uniform(-0.05, 0.05)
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
        if self.geom == 2:         # one or two dilations close small loops: thicken by a fraction of a pixel instead
            img = thickness(img, rng.uniform(0.0, 1.6 if self.thick_p[0] > 0.5 else 0.6))
            thick = 1.0
        if thick < self.thick_p[0]:
            img = cv2.dilate(img, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
        if thick < self.thick_p[1]:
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
    number of words (little padding).  Sources: dictionary lines (SynthLines) and, if a
    word bank is given, cut-and-paste lines in Bernays's hand (BankLines)."""

    def __init__(self, bs=24, seed=0, max_px=24 * 1300, bank=None, bank_prob=0.6, heldout=(), aug=1.0, excluded_lines=(), aug_set=1, geom=1, offsets=None, bank_rare=None,
                 with_1927=True, **kw):
        self.aug_set, self.geom, self.offsets, self.bank_rare, self.with_1927 = aug_set, geom, offsets, bank_rare, with_1927
        self.bs, self.seed, self.max_px, self.kw = bs, seed, max_px, kw
        self.excluded = {tuple(x) for x in excluded_lines}      # (page, line): no crops of these lines are pasted
        self.bank, self.bank_prob, self.heldout, self.aug = bank, bank_prob, tuple(heldout), aug
        self.ds = None

    def __iter__(self):
        from htr.data import collate
        info = torch.utils.data.get_worker_info()
        wid = info.id if info else 0
        if self.ds is None:
            self.ds = SynthLines(seed=self.seed * 97 + wid, aug=self.aug, geom=self.geom, **self.kw)
            self.bl = BankLines(self.bank, lm_sentences(self.heldout, self.with_1927), self.ds, aug=self.aug, exclude=self.excluded, heldout=self.heldout,
                                geom=self.geom, offsets=self.offsets, rare_floor=self.bank_rare) if self.bank else None
        rng = random.Random(self.seed * 7919 + wid)
        nprng = np.random.RandomState(self.seed * 31 + wid)
        lo, hi = self.ds.nw
        while True:
            src = self.bl if (self.bl is not None and rng.random() < self.bank_prob) else self.ds
            k = rng.randint(lo, hi)
            src.nw = (max(lo, k - 1), min(hi, k + 1))
            items = []
            for _ in range(self.bs):
                img, text = src.make(rng, nprng)
                if self.aug > 0:
                    img = (augment2 if self.aug_set == 2 else augment)(img, rng, self.aug * (0.7 if src is self.ds else 1.0))
                items.append((torch.from_numpy(img.astype(np.float32) / 255.0)[None], torch.tensor(encode(text), dtype=torch.long), -1))
            src.nw = (lo, hi)
            W = max(x.shape[2] for x, _, _ in items)
            n = max(4, min(self.bs, self.max_px // max(W, 1)))
            yield collate(items[:n])


FORMULA_TOK = "¤"


class BankLines:
    """Cut-and-paste lines in Bernays's own hand: word crops from the word bank
    (training pages only) arranged in the order of real sentences from the
    language-model text; words without a crop are taken from the Ruess
    dictionary outlines, or skipped (the target text contains exactly what is drawn)."""

    def __init__(self, bank="/project/data/wordbank", sentences=None, ruess: SynthLines | None = None, min_logp=None,
                 words=(1, 12), max_w=1400, aug=1.0, seed=0, ruess_prob=0.5, drop_worst=0.3, exclude=(), heldout=(), geom=1, offsets=None, rare_floor=None):
        # offsets: json {page_line: px} with the height of each source line's writing line relative to its ink centre
        # (data/agents/augment/baseline.py); the estimates are noisy, so 0.45 of the offset is taken out
        off = json.load(open(offsets)) if (geom == 2 and offsets) else {}
        self.geom, self.off = geom, {}
        recs = [json.loads(l) for l in open(f"{bank}/index.jsonl", encoding="utf-8")]
        recs = [r for r in recs if r["page"] not in set(heldout)]      # no crops of held-out pages, whatever the bank was built from
        for r in recs:                       # typing errors of the transcription (annotations/typos.tsv); a crop whose
            t = fix_typos(r["tok"])          # correction is two words stays out (it would be drawn as one)
            r["tok"] = t if " " not in t else r["tok"]
        recs = [r for r in recs if fix_typos(r["tok"]) == r["tok"]]
        exclude = set(exclude)
        if min_logp is None:        # relative to the bank: drop the worst-aligned crops (the scale of the scores depends on the model)
            min_logp = float(np.quantile([r["logp_char"] for r in recs], drop_worst))
        # A word crop next to a formula can contain formula ink (the placeholder has no extent of its own).
        # Such a crop is used only if it is not wider than the word usually is.
        toks = {(r["page"], r["line"], r["k"]): r["tok"] for r in recs}
        nxt = lambda r: any(toks.get((r["page"], r["line"], r["k"] + d), "").startswith(FORMULA_TOK) for d in (-1, 1))
        free = {}
        for r in recs:
            if not nxt(r):
                free.setdefault(r["tok"], []).append(r["x1"] - r["x0"])
        per_char = float(np.quantile([(r["x1"] - r["x0"]) / max(1, len(r["tok"])) for r in recs if not nxt(r)], 0.85))
        # rare_floor: the score cut is relative to all crops, and the recogniser that scored them knows rare
        # words least, so the cut removes most crops of the forms seen once (56 % of them against 16 % of the
        # frequent ones: data/agents/advice_kit/REPORT.md).  With rare_floor = a lower quantile, a word that
        # would be left without any crop keeps its best one that passes every other check and lies above the
        # lower quantile.  "Word" = the first run of letters, so that "menge," does not count as a new form
        # when "menge" has crops (both points from an outside reader's review).
        def geom_ok(r):
            if (r["x1"] - r["x0"]) < 6 or r.get("approx") or (r["page"], r["line"]) in exclude:
                return False
            if nxt(r) and not r["tok"].startswith(FORMULA_TOK):
                w = r["x1"] - r["x0"]
                ref = 1.4 * float(np.median(free[r["tok"]])) + 8 if len(free.get(r["tok"], ())) >= 2 else per_char * len(r["tok"]) + 12
                if w > ref:
                    return None             # too wide next to a formula (counted)
            return True
        stem = lambda t: (re.search(r"[a-zäöüß]+", t.lower()) or re.match(r".*", t)).group(0)
        rescued = set()
        if rare_floor is not None:
            floor2 = float(np.quantile([r["logp_char"] for r in recs], rare_floor))
            have = {stem(r["tok"]) for r in recs if r["logp_char"] >= min_logp and geom_ok(r)}
            best = {}
            for r in recs:
                k = stem(r["tok"])
                if k not in have and floor2 <= r["logp_char"] < min_logp and geom_ok(r) and (k not in best or r["logp_char"] > best[k]["logp_char"]):
                    best[k] = r
            rescued = {r["id"] for r in best.values()}
        self.n_rescued = len(rescued)
        self.rescued = sorted(rescued)
        self.bank, self.n_dropped_wide = {}, 0
        for r in recs:
            if (r["logp_char"] < min_logp and r["id"] not in rescued) or (r["x1"] - r["x0"]) < 6 or r.get("approx") or (r["page"], r["line"]) in exclude:
                continue
            if geom_ok(r) is None:
                self.n_dropped_wide += 1
                continue
            self.off[f"{bank}/img/{r['id']}.png"] = 0.45 * float(np.clip(off.get(f"{r['page']}_{r['line']}", 0.0), -12, 12))
            self.bank.setdefault(r["tok"], []).append(f"{bank}/img/{r['id']}.png")
        self.sents = [s for s in (sentences or []) if len(s) >= 1]
        self.ruess = ruess
        self.nw, self.max_w, self.aug, self.ruess_prob = words, max_w, aug, ruess_prob
        self.cache = {}
        self.toks = sorted(self.bank)
        cnt = np.array([len(self.bank[t]) for t in self.toks], float)
        self.p = np.sqrt(cnt) / np.sqrt(cnt).sum()

    def _img(self, path):
        im = self.cache.get(path)
        if im is None:
            im = cv2.imread(path, 0)
            d = int(round(self.off.get(path, 0.0)))
            if im is not None and d:
                im = cv2.warpAffine(im, np.float32([[1, 0, 0], [0, 1, -d]]), (im.shape[1], im.shape[0]))
            if len(self.cache) < 40000:
                self.cache[path] = im
        return im

    def _ruess_word(self, word, rng):
        if self.ruess is None or word not in self.ruess.by_word:
            return None
        kinds = self.ruess.by_word[word]
        kind = "ab" if ("ab" in kinds and rng.random() < 0.5) else ("ol" if "ol" in kinds else next(iter(kinds)))
        r = rng.choice(kinds[kind])
        im = self.ruess._img(r["img"])
        if im is None:
            return None
        im = im.copy(); im[im < 45] = 0
        im = cv2.dilate(im, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
        im = cv2.GaussianBlur(im, (0, 0), 0.8)
        dy = int(round(float(np.clip(r.get("dy", 0.0), -14, 14)) * 0.8))
        out = np.zeros_like(im)
        a0, a1 = max(0, dy), min(LINE_H, LINE_H + dy)
        out[a0:a1] = im[a0 - dy:a1 - dy]
        return out

    def make(self, rng: random.Random, nprng: np.random.RandomState):
        k = rng.randint(*self.nw)
        if self.sents and rng.random() < 0.8:
            s = rng.choice(self.sents)
            a = rng.randrange(0, max(1, len(s) - k + 1))
            want = s[a:a + k]
        else:
            want = [self.toks[i] for i in nprng.choice(len(self.toks), size=k, p=self.p)]
        canvas = np.zeros((LINE_H, self.max_w), np.float32)
        x = rng.randint(2, 10)
        texts = []
        for tok in want:
            pieces = []
            if tok in self.bank and not (self.ruess is not None and rng.random() < 0.1 and tok in self.ruess.by_word):
                pieces.append((self._img(rng.choice(self.bank[tok])), tok))
            else:
                core = tok.strip(".,:;!?()„“")
                lead, trail = tok[: len(tok) - len(tok.lstrip("(„"))], tok[len(tok.rstrip(".,:;!?)“")):]
                im = self._img(rng.choice(self.bank[core])) if core in self.bank else None
                if im is None and core and rng.random() < self.ruess_prob:
                    im = self._ruess_word(core, rng)
                if im is None:
                    continue
                pieces.append((im, core))
                # attach punctuation glyphs when we have them (no space in the text)
                for ch in trail:
                    if ch in self.bank:
                        pieces.append((self._img(rng.choice(self.bank[ch])), "\x00" + ch))
            for im, txt in pieces:
                if im is None:
                    continue
                w = im.shape[1]
                if x + w + 2 > self.max_w:
                    break
                dy = int(round(rng.uniform(-2.5, 2.5) if self.geom == 1 else rng.uniform(-1.0, 1.0)))
                a0, a1 = max(0, dy), min(LINE_H, LINE_H + dy)
                canvas[a0:a1, x:x + w] = np.maximum(canvas[a0:a1, x:x + w], im[a0 - dy:a1 - dy].astype(np.float32))
                glue = txt.startswith("\x00")
                if glue and texts:
                    texts[-1] += txt[1:]
                else:
                    texts.append(txt.lstrip("\x00"))
                x += w + int(rng.uniform(3, 26) if rng.random() > 0.1 else rng.uniform(26, 60))
        if not texts:
            return self.make(rng, nprng)
        img = canvas[:, : min(self.max_w, x + 4)].astype(np.uint8)
        return img, " ".join(texts)


def lm_sentences(heldout_pages, with_1927=True):
    """Written-token sequences (space separated; punctuation attached) from the in-domain text, excluding held-out pages.
    with_1927=False leaves out the transcription of the 1927 lecture: a recogniser that is to be tested on the 1927
    photographs must not have seen its sentences as templates of cut-and-paste lines."""
    out = []
    for ln in open("/project/data/lm/bernays_2930.jsonl", encoding="utf-8"):
        r = json.loads(ln)
        if set(r["pages"]) & set(heldout_pages):
            continue
        for para in r["text"].split("\n"):
            t = para.split()
            if t:
                out.append(t)
    from sources27 import lecture_1927
    if not with_1927:
        return out
    for para in lecture_1927().split("\n"):
        t = para.split()
        if t:
            out.append(t)
    return out
