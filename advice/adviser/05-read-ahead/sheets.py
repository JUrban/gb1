"""Contact sheet descriptor and ordering from the previous public study."""

import csv
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

SKIP = {25, 45, 64, 85, 91, 113, 30, 53, 89, 118}


def tsv(root, name):
    with open(
        Path(root) / "transcription" / (name + ".tsv"), encoding="utf-8", newline=""
    ) as f:
        return list(csv.DictReader(f, delimiter="\t"))


def features(cell):
    # Histograms of ink mass and gradient orientations. Only pixels within the
    # cell are used. No labels, column/row IDs, box widths or CTC scores as input.
    ink = np.maximum(0.0, (255.0 - cell.astype(float)) / 255.0 - 0.12)
    y, x = np.indices(ink.shape).astype(float)
    assert ink.sum() > 0
    mass = ink / ink.sum()
    my, mx = (y * mass).sum(), (x * mass).sum()
    sy, sx = (
        np.sqrt(((y - my) ** 2 * mass).sum()),
        np.sqrt(((x - mx) ** 2 * mass).sum()),
    )
    gy, gx = np.gradient(gaussian_filter(ink, 1.15))
    mag = np.hypot(gx, gy)
    theta = np.arctan2(gy, gx) % np.pi
    feat = [ink] + [
        mag * np.maximum(0.0, np.cos(2 * (theta - k * np.pi / 6))) ** 3
        for k in range(6)
    ]

    def describe(v, u):
        # Linear spatial interpolation and faint smoothing in feature space
        h, w = 10, 16
        v = np.clip(v * h, 0, h - 1.00001)
        u = np.clip(u * w, 0, w - 1.00001)
        idx = v.astype(int) * w + u.astype(int)
        dv, du = v % 1, u % 1
        hist = np.zeros((len(feat), h * w))
        for off, wt in (
            (0, (1 - du) * (1 - dv)),
            (1, du * (1 - dv)),
            (w, (1 - du) * dv),
            (w + 1, du * dv),
        ):
            for k, arr in enumerate(feat):
                hist[k] += np.bincount(
                    (idx + off).ravel(), (wt * arr).ravel(), minlength=h * w
                )
        hist = np.sqrt(gaussian_filter(hist.reshape(-1, h, w), (0, 0.55, 0.55)))
        hist = hist.reshape(len(feat), -1)
        return np.concatenate(
            [
                hist[0] / np.linalg.norm(hist[0]),
                (hist[1:] / np.linalg.norm(hist[1:])).ravel(),
            ]
        ) / np.sqrt(2)

    unit = describe(
        0.45 + (y - my) / (5 * max(1.0, sy)), 0.47 + (x - mx) / (5 * max(1.0, sx))
    )
    size = describe(0.45 + (y - my) / 90, 0.47 + (x - mx) / 150)
    pos = describe(y / 96, 0.47 + (x - mx) / 150)
    return unit, size, pos, np.array([np.log1p(sy), np.log1p(sx), (my - 48) / 25])


def sheet_data(root):
    rows = [r for r in tsv(root, "lexicon") if r["confidence"] in ("H", "M")][:240]
    forms = defaultdict(list)
    for r in tsv(root, "occurrences"):
        forms[r["norm"]].append(r)
    samples, feats = [], []
    for i, r in enumerate(rows):
        if i % 30 == 0:
            with Image.open(
                Path(root) / f"edition/outlines/sheet_{i // 30 + 1:02}.jpg"
            ) as f:
                sheet = np.asarray(f.convert("L"))
        # Same order as src/edition/lexicon.py, including its stable tie break.
        ex = sorted(
            forms[r["norm"]],
            key=lambda o: (o["alignment"] != "hand", -float(o["logp"])),
        )[:8]
        assert " ".join(o["crop"] for o in ex[:5]) == r["exemplars"]
        y0 = (i % 30) * 100 + 2
        n_visible = sum(
            sheet[y0 : y0 + 96, 194 + j * 150 : 194 + j * 150 + 142].min() < 200
            for j in range(8)
        )
        assert n_visible == len(ex)
        for j, o in enumerate(ex):
            pg = int(o["page"])
            if pg in SKIP or o["alignment"] != "hand":
                continue
            y, x = (i % 30) * 100 + 2, 190 + j * 150 + 4
            feats.append(features(sheet[y : y + 96, x : x + 142]))
            samples.append((o["norm"], pg, o["written"], o["crop"]))
    return samples, (np.stack(f) for f in zip(*feats))
