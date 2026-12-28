"""Test the fixed 1929/30 letter comparisons on other photographs from 1927."""

import json
from collections import Counter, defaultdict
from statistics import mean

import cv2
import numpy as np

import centres106 as c
import pool106 as p

f = p.f
MODELS = {
    "direct": "separate_avg",
    "opposite": "opposite_avg",
    "no_pair_photos": "unpaired_photos_avg",
}


def counts(mask, x, y):
    """Average uncleaned ink mass over the same nine shifts at every probe."""
    if not (0 <= x < mask.shape[1] and 0 <= y < mask.shape[0]):
        raise ValueError("point outside page")
    raw = []
    for dx, dy in f.OFFSETS:
        rows = np.clip(y + dy + np.arange(-60, 60), 0, mask.shape[0] - 1)
        cols = np.clip(x + dx + np.arange(-80, 80), 0, mask.shape[1] - 1)
        a = mask[np.ix_(rows, cols)]
        raw.append([-np.count_nonzero(a[:, :60]), np.count_nonzero(a[:, 100:])])
    return np.asarray(raw)[f.WINDOWS].mean(1)


def features(records):
    """Read only the selected 1927 images. Use the archived rectification."""
    pages = defaultdict(list)
    for i, r in enumerate(records):
        if r.point is not None:
            pages[r.page].append(i)
    from ink import darkness, ink_mask

    samples = np.zeros((len(records), len(f.OFFSETS), 12 * 12 * 9))
    masses = np.zeros((len(records), len(f.v.OFFSETS), 2))
    for name, idx in pages.items():
        rgb = p.camera(name)
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        mask = ink_mask(darkness(rgb))
        for i in idx:
            samples[i] = f.grid(gray, *records[i].point)
            masses[i] = counts(mask, *records[i].point)
    # Empty slots keep their original indices but are excluded in comparisons.
    return samples, {s: masses[:, :, k] for k, s in enumerate(f.SIDES)}


def predict(train, base, target):
    """Indices 0..len(train)-1 are always the old development set."""
    inputs = f.views(np.concatenate([base, target]))
    scores = f.fit(
        train, inputs, np.arange(len(train)), len(train) + np.arange(len(target))
    )
    return {
        name: {k: scores[model][k] for k in f.SIDES} for name, model in MODELS.items()
    }


def credit(a, b):
    """Matrix of comparison credits for all independent offsets, diagonal for common shifts."""
    delta = a[:, None] - b[None, :]
    if not np.isfinite(delta).all():
        raise ValueError("missing reference class or invalid score")
    return np.where(np.abs(delta) <= 1e-10, 0.5, (delta > 0).astype(float))


def matrices(cases, scores):
    return np.stack(
        [credit(scores[t.side][t.pair], scores[t.side][t.single]) for t in cases]
    )


def sensitivity(values):
    return dict(
        all_win=int((values == 1).all(1).sum()),
        all_loss=int((values == 0).all(1).sum()),
        changes=int((values.max(1) != values.min(1)).sum()),
        mean=round(float(values.mean()), 5),
    )


def metric(cases, grids):
    nominal = grids[:, f.CENTRE, f.CENTRE]
    photos = defaultdict(list)
    for t, v in zip(cases, nominal, strict=True):
        photos[t.photo].append(float(v))
    return dict(
        wins=float(nominal.sum()),
        ties=int((nominal == 0.5).sum()),
        photo_mean=round(mean(mean(v) for v in photos.values()), 5),
        common=sensitivity(grids.diagonal(axis1=1, axis2=2)),
        independent=sensitivity(grids.reshape(len(cases), -1)),
    )


def panel(cases, scores):
    if not cases:
        return dict(n=0)
    grid = {k: matrices(cases, v) for k, v in scores.items()}
    order = np.array([t.earlier for t in cases], float)
    grid["earlier"] = np.broadcast_to(order[:, None, None], grid["direct"].shape)
    outcomes = Counter()
    outcomes_by_vote = {
        (1, 1): "both",
        (1, 0): "direct",
        (0, 1): "ink",
        (0, 0): "neither",
    }
    if "ink" in grid:
        for a, b in zip(
            grid["direct"][:, f.CENTRE, f.CENTRE],
            grid["ink"][:, f.CENTRE, f.CENTRE],
            strict=True,
        ):
            label = outcomes_by_vote.get((a, b), "tie")
            outcomes[label] += 1
    return dict(
        n=len(cases),
        ink_overlap=outcomes,
        photos=len({t.photo for t in cases}),
        rows=len({t.row for t in cases}),
        letters=len({t.letter for t in cases}),
        methods={k: metric(cases, m) for k, m in grid.items()},
    )


def summarize(records, scores):
    all_pairs = list(c.comparisons(records))
    cases = [t for t in all_pairs if records[t.pair].point and records[t.single].point]
    groups = {
        "all": cases,
        "earlier": [t for t in cases if t.earlier],
        "later": [t for t in cases if not t.earlier],
    }
    for side in f.SIDES:
        group = [t for t in cases if t.side == side]
        groups[side] = group
        for tag, first in (("earlier", True), ("later", False)):
            groups[side + "_" + tag] = [t for t in group if t.earlier == first]
    by_photo = []
    for photo in sorted({t.photo for t in cases}):
        small = panel([t for t in cases if t.photo == photo], scores)
        by_photo.append(
            dict(n=small["n"], **{k: r["wins"] for k, r in small["methods"].items()})
        )
    return dict(
        letters=len(records),
        missing_centres=sum(r.point is None for r in records),
        comparisons=len(all_pairs),
        missed=len(all_pairs) - len(cases),
        panels={k: panel(group, scores) for k, group in groups.items()},
        by_photo=by_photo,
    )


def selective(cases, scores):
    """Exploratory abstention rule. Require the two score intervals to be disjoint."""
    out = {}
    for side in ("all", *f.SIDES):
        part = [t for t in cases if side == "all" or t.side == side]
        decided = []
        for t in part:
            a, b = scores[t.side][t.pair], scores[t.side][t.single]
            if a.min() > b.max() + 1e-10:
                decided.append((t, 1))
            elif b.min() > a.max() + 1e-10:
                decided.append((t, 0))
        out[side] = dict(
            n=len(part),
            kept=len(decided),
            wins=sum(ok for _, ok in decided),
            earlier=sum(int(t.earlier) for t, _ in decided),
            photos=len({t.photo for t, _ in decided}),
            rows=len({t.row for t, _ in decided}),
            centres=len({i for t, _ in decided for i in (t.pair, t.single)}),
        )
    return out


def old_check(train, base):
    """Repeat the exploratory gate on the old within-row contrasts, excluding the test photo."""
    import report105 as prior

    cases = [
        c.Comparison(
            train[i].photo,
            (train[i].photo, train[i].row),
            train[i].symbol,
            i,
            j,
            k,
            i < j,
        )
        for i, j, k in prior.contrasts(train)
        if train[i].row == train[j].row
    ]
    scores = f.out_of_photo(train, f.views(base))["separate_avg"]
    m = metric(cases, matrices(cases, scores))
    if len(cases) != 40 or m["wins"] != 33:
        raise ValueError("old comparisons changed")
    return selective(cases, scores)


def audit():
    cv2.setNumThreads(1)
    records = c.read()
    train, base = f.develop()
    if len(train) != 269 or len({r.photo for r in train}) != 17:
        raise ValueError("training inventory changed")
    target, ink = features(records)
    scores = predict(train, base, target)
    result = summarize(records, dict(scores, ink=ink))
    matched = [
        t
        for t in c.comparisons(records)
        if records[t.pair].point and records[t.single].point
    ]
    result["selective"] = {
        "1927": selective(matched, scores["direct"]),
        "1929/30": old_check(train, base),
    }
    return result


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, indent=2))
