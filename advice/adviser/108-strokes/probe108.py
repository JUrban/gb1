"""Suppress selected gradients in study 106 without changing a photograph or a training mean."""

import json
import sys
from collections import Counter
from statistics import median

import cv2
import numpy as np

import regions108 as reg

sys.path.insert(0, str(reg.HERE.parent / "107-same"))
import audit107 as a  # noqa: E402

f = a.f
MODES = ("omit", "diffuse")


def crop(gray, x, y):
    # The old detector clips the windows but requires every probe centre on paper.
    if not (20 <= x < gray.shape[1] - 20 and 20 <= y < gray.shape[0] - 20):
        raise ValueError("probe outside photo")
    rows = np.clip(np.arange(y - 81, y + 81), 0, len(gray) - 1)
    cols = np.clip(np.arange(x - 101, x + 101), 0, gray.shape[1] - 1)
    return gray[np.ix_(rows, cols)]


def photos(records, ids):
    patches = {}
    for page in sorted({records[i].page for i in ids}):
        rgb = a.old.p.camera(page)
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        for i in ids:
            if page == records[i].page:
                patches[i] = crop(gray, *records[i].point)
    return patches


def gradients(gray):
    """Preserve the original spatial bins, edge convention and unsigned orientations."""
    dx, dy = (cv2.Sobel(gray, cv2.CV_64F, i, 1 - i) for i in (1, 0))
    bins = np.floor(np.arctan2(dy, dx) * 9 / np.pi).astype(int) % 9
    mag = np.hypot(dx, dy)
    return np.eye(9)[bins] * mag[..., None]


def intervene(hist, mask, mode):
    out = hist.copy()
    if mode == "omit":
        out[mask] = 0
    elif mode == "diffuse":
        out[mask] = hist[mask].mean(-1, keepdims=True)
    else:
        raise ValueError(mode)
    return out


def grid(hist):
    features = []
    for dx, dy in f.OFFSETS:
        box = hist[21 + dy : 141 + dy, 21 + dx : 181 + dx]
        cells = f.v.unit(box.reshape(12, 10, 16, 10, 9).sum((1, 3)))
        side = cells[:, np.r_[0:6, 10:16], :]
        features.append(f.v.unit(side.ravel()))
    return np.stack(features)


def variants(gray, shapes):
    hist = gradients(gray)
    raw = grid(hist)
    np.testing.assert_allclose(raw, f.grid(gray, 101, 81), rtol=0, atol=1e-12)
    yield "raw", raw
    parts = reg.masks(gray, shapes)
    masks = {"first": parts[0]}
    if len(parts) == 2:
        masks.update(next=parts[1], both=parts[0] | parts[1])
    for arm, mask in masks.items():
        for mode in MODES:
            yield mode + "_" + arm, grid(intervene(hist, mask, mode))


def score(train, base, patches, regions):
    keys, grids = [], []
    for i in sorted(regions):
        for key, values in variants(patches[i], regions[i][1]):
            keys.append((i, key))
            grids.append(values)
    # Fit on the same 269 letters. The interventions are queries only.
    scores = f.fit(
        train,
        f.views(np.concatenate([base, grids])),
        np.arange(len(train)),
        len(train) + np.arange(len(keys)),
    )
    values = scores["separate_mid"]["right"]
    return dict(zip(keys, values, strict=True))


def changes(scores, ids, arm):
    diffs = [float((scores[i, arm] - scores[i, "raw"])[f.CENTRE]) for i in ids]
    down = sum(x < -a.EPS for x in diffs)
    up = sum(x > a.EPS for x in diffs)
    return dict(
        n=len(ids),
        down=down,
        up=up,
        same=len(ids) - down - up,
        median=round(median(diffs), 6),
    )


def choices(scores, cases, pos="raw", neg="raw"):
    """Reference comparisons always put the positive first."""

    def pick(i, j):
        x, y = scores[i, pos], scores[j, neg]
        return (
            a.vote(x, y),
            a.vote(x, y, True),
            a.vote(x[f.CENTRE : f.CENTRE + 1], y[f.CENTRE : f.CENTRE + 1]),
        )

    return np.array([pick(i, j) for i, j in cases])


def report(reference, now):
    def row(before, after):
        count = Counter(after.tolist())
        return dict(
            right=count[1],
            reverse=count[-1],
            pass_count=count[0],
            changed=int(np.count_nonzero(before != after)),
        )

    return {
        name: row(reference[:, k], now[:, k])
        for k, name in enumerate(("rank", "strict", "centre"))
    }


def examples(scores, i, j):
    """Which member is preferred when intervening on just one member?"""
    out = {}
    for k, other in ((i, j), (j, i)):
        for (idx, arm), x in scores.items():
            if idx != k:
                continue
            y = scores[other, "raw"]
            left, right = (x, y) if k == i else (y, x)
            out[f"{k}_{arm}"] = [
                round(float(v), 6) for v in (x.min(), x[f.CENTRE], x.max())
            ] + [a.vote(left, right), a.vote(left, right, True)]
    return out


def summarize(records, regions, scores):
    cases = [
        (c.pair, c.single) for c in a.old.c.comparisons(records) if c.side == "right"
    ]
    pos = sorted({i for i, j in cases})
    neg = sorted({j for i, j in cases})
    if (len(cases), len(pos), len(neg)) != (18, 16, 17) or set(regions) != set(
        pos + neg
    ):
        raise ValueError("case inventory changed")
    if any((regions[i][0] == ")") != records[i].mark.right for i in regions):
        raise ValueError("region labels disagree")
    base = choices(scores, cases)
    if [(base[:, k] == 1).sum() for k in range(3)] != [8, 2, 14] or (
        base[:, 0] == -1
    ).sum() != 1:
        raise ValueError("baseline changed")
    groups = {"true": pos, "false": neg}
    for tag, cond in (("before_y", True), ("other", False)):
        groups[tag] = [i for i in neg if regions[i][0].endswith("y") == cond]

    def support(ids):
        return dict(
            n=len(ids), photos=len({a.old.p.photo(records[i].page) for i in ids})
        )

    result = dict(
        support={
            name: support(ids) for name, ids in dict(groups, all=pos + neg).items()
        },
        baseline=report(base, base),
        p50=examples(scores, 24, 25),
        p53=examples(scores, 34, 35),
    )
    for mode in MODES:
        outcomes = {}
        for group, ids in groups.items():
            arms = ("first",) if group == "true" else ("first", "next", "both")
            outcomes[group] = {
                arm: changes(scores, ids, mode + "_" + arm) for arm in arms
            }
        paired = {"positive": report(base, choices(scores, cases, pos=mode + "_first"))}
        for arm in ("first", "next", "both"):
            paired[arm] = report(base, choices(scores, cases, neg=mode + "_" + arm))
        result[mode] = dict(sites=outcomes, contrasts=paired)
    return result


def audit():
    cv2.setNumThreads(1)
    regions = reg.load()
    records = a.old.c.read()
    train, base = f.develop()
    if len(train) != 269 or len(records) != 85 or len({t.photo for t in train}) != 17:
        raise ValueError("study 106 inputs changed")
    scores = score(train, base, photos(records, regions), regions)
    return summarize(records, regions, scores)


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, indent=2))
