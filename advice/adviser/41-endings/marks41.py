"""Compute only the planned terminal features. Keep this cache private."""

import argparse
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import binary_fill_holes

KITS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KITS / "39-zahlsein"))
from loops import from_original, manifest, mapping, measure, segment_page
from suffix39 import boxes, select

ROOT = KITS.parents[1]

LETTERS = "sner"
RESERVED = {25, 45, 64, 85, 91, 113}


def pairs(vocabulary, letter):
    words = set(vocabulary)
    return sorted(
        (w, w + letter)
        for w in words
        if len(w) >= 3 and w + letter in words and w + letter != "eins"
    )


def features(mask):
    """Integrate a piecewise-constant column profile into exact equal-width bins."""
    h, w = mask.shape
    ratio = measure(mask)["ratio"]
    runs = mask[0].astype(int) + (mask[1:] & ~mask[:-1]).sum(axis=0)
    profile = np.stack(
        (
            mask.argmax(axis=0) / h,
            1 - mask[::-1].argmax(axis=0) / h,
            mask.mean(axis=0),
            runs,
            (binary_fill_holes(mask) & ~mask).mean(axis=0),
        ),
        axis=1,
    )

    def edge(start):
        boundaries = (start + np.arange(9)) * w / 20
        # Evaluate the integral at bin edges, including fractional pixels.
        whole = np.minimum(np.floor(boundaries).astype(int), w - 1)
        before = np.vstack((np.zeros(5), profile.cumsum(axis=0)[:-1]))
        integral = before[whole] + (boundaries - whole)[:, None] * profile[whole]
        return (np.diff(integral, axis=0) * 20 / w).ravel()

    return np.r_[edge(12), edge(0), ratio, w, h].round(10)


def page(job):
    rec, regions = job
    p = rec["page"]
    if p in RESERVED:
        raise ValueError("reserved")
    cv2.setNumThreads(1)
    seg = segment_page(from_original(rec))
    out = {}
    for (r, c), bound in regions.items():
        x, y, w, h, area = map(int, seg["stats"][c])
        if c not in seg["lines"][r].cc or bound != [x, y, x + w, y + h]:
            raise ValueError(f"moved component {(p, r, c)}")
        mask = seg["lab"][y : y + h, x : x + w] == c
        if mask.sum() != area:
            raise ValueError("partial mask")
        out[p, r, c] = features(mask)
    return out


def collect(gallery, census):
    with np.load(gallery) as a:
        inds = a["keys"].tolist()
        words = a["names"].tolist()
    named = defaultdict(dict)
    for (p, r, j), word in zip(inds, words, strict=True):
        if p in RESERVED or j in named[p, r]:
            raise ValueError("reserved or duplicate")
        if (p, r, j) != (22, 20, 10):
            named[p, r][j] = word
    bounds = boxes(named)
    vocab = {w for row in named.values() for w in row.values()}
    wanted = {w for l in LETTERS for pair in pairs(vocab, l) for w in pair}
    with np.load(census) as a:
        k = a["keys"]
    rows = defaultdict(list)
    for (p, r, c), ix in mapping(k).items():
        if p in RESERVED:
            raise ValueError("reserved census")
        rows[p, r].append(ix)
    jobs = defaultdict(dict)
    entries = []
    for (p, r), row in sorted(named.items()):
        for j, w in sorted(row.items()):
            if w not in wanted:
                continue
            ix = select(rows[p, r], k, *bounds[p, r][j], False)
            c = -1
            if ix is not None:
                c = int(k[ix, 3])
                jobs[p][r, c] = k[ix, 4:].tolist()
            entries.append((p, r, j, c, w))
    return jobs, entries


def save(gallery, census, out, n):
    if out.resolve().is_relative_to(ROOT) or out.suffix != ".npz":
        raise ValueError("use an external private .npz file")
    jobs, entries = collect(gallery, census)
    bypage = {a["page"]: a for a in manifest()}
    print(
        len(jobs),
        "pages",
        len(entries),
        "targets",
        sum(len(d) for d in jobs.values()),
        "selected",
        file=sys.stderr,
    )
    with ProcessPoolExecutor(max_workers=n) as pool:
        values = {
            key: v
            for d in pool.map(page, [(bypage[p], j) for p, j in jobs.items()])
            for key, v in d.items()
        }
    x = np.array(
        [values[p, r, c] if c != -1 else np.zeros(83) for p, r, _, c, w in entries]
    )
    if not np.isfinite(x).all():
        raise ValueError("nonfinite feature")
    with out.open("xb") as f:
        np.savez_compressed(
            f, keys=[e[:4] for e in entries], names=[e[-1] for e in entries], x=x
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for arg in ("gallery", "census", "out"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("--jobs", type=int, default=3)
    a = parser.parse_args()
    save(a.gallery, a.census, a.out, a.jobs)
