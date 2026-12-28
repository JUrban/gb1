"""Aggregate controls and sensitivity checks. No manuscript text or positions in output."""

import json
from collections import defaultdict

import cv2
import numpy as np

import flanks105 as f

EPS = 1e-10


def grid_stats(scores):
    good = np.isfinite(scores).all(axis=1)
    valid = scores[good]
    calls = valid > EPS
    return dict(
        n=len(valid),
        missing=int((~good).sum()),
        centre=int(calls[:, f.CENTRE].sum()),
        ties=int((abs(valid) <= EPS).sum()),
        always=int(calls.all(1).sum()),
        ever=int(calls.any(1).sum()),
    )


def census(data, scores, hand=False):
    selected = [i for i, r in enumerate(data) if not hand or r.page in (122, 123)]
    out = {}
    for n, key in enumerate(("neither", "single", "both")):
        ids = [i for i in selected if data[i].left + data[i].right == n]
        out[key] = grid_stats(scores[ids])
    return out


def contrasts(data):
    """Compare scores on the missing side only. The other side has a parenthesis in both."""
    for i, a in enumerate(data):
        if not a.pair:
            continue
        for j, b in enumerate(data):
            if a.photo == b.photo and a.symbol == b.symbol and b.left != b.right:
                yield i, j, "right" if b.left else "left"


def rank(data, scores, pairs):
    by_photo = defaultdict(list)
    ties = 0
    for i, j, k in pairs:
        delta = scores[k][i, f.CENTRE] - scores[k][j, f.CENTRE]
        if not np.isfinite(delta):
            continue
        tie = abs(delta) <= EPS
        ties += int(tie)
        by_photo[data[i].photo].append(0.5 if tie else int(delta > 0))
    local = list(by_photo.values())
    values = [v for group in local for v in group]
    return dict(
        n=len(values),
        missing=len(pairs) - len(values),
        wins=sum(values),
        ties=ties,
        photos=len(local),
        mean_photo=round(float(np.mean([np.mean(x) for x in local])), 4)
        if local
        else None,
    )


def matched(data, models):
    pairs = list(contrasts(data))
    groups = {
        "photo": pairs,
        "row": [(i, j, k) for i, j, k in pairs if data[i].row == data[j].row],
        **{s: [p for p in pairs if p[-1] == s] for s in f.SIDES},
    }
    out = {}
    for name, items in groups.items():
        out[name] = dict(
            pairs=len({i for i, _, _ in items}),
            singles=len({j for _, j, _ in items}),
            symbols=len({data[i].symbol for i, _, _ in items}),
            scores={
                k: rank(data, models[k], items)
                for k in (
                    "separate_avg",
                    "opposite_avg",
                    "unpaired_avg",
                    "unpaired_photos_avg",
                )
            },
        )
    return out


def side_check(data, scores):
    """Nominal predictions of the individual signs, conditional on each label pattern."""
    keys = ("neither", "left", "right", "both")
    counts = {k: dict.fromkeys((*keys, "missing"), 0) for k in keys}
    for i, r in enumerate(data):
        actual = keys[int(r.left) + 2 * int(r.right)]
        a, b = (scores[k][i, f.CENTRE] for k in f.SIDES)
        pred = (
            keys[int(a > EPS) + 2 * int(b > EPS)]
            if np.isfinite([a, b]).all()
            else "missing"
        )
        counts[actual][pred] += 1
    return counts


def probes(names, models):
    out = {}
    for i, name in enumerate(names):
        out[name] = {}
        for model, values in models.items():
            counts = {}
            for side, scores in values.items():
                s = scores[i]
                if not np.isfinite(s).all():
                    raise ValueError("insufficient support in full development set")
                counts[side] = [int(s[f.CENTRE] > EPS), int((s > EPS).sum())]
            out[name][model] = counts
    return out


def compare_old(report):
    old = json.loads((f.PRIOR / "visual_counts.json").read_text())
    for key, prior in (("both", "both"), ("neither", "none"), ("single", "one")):
        now = report["all"]["joint"][key]
        prev = old["held_photo_grid"][prior]
        if (
            now["missing"]
            or now["ties"]
            or now["n"] != old["classes"][prior]["n"]
            or now["centre"] != prev["centre_yes"]
            or now["always"] != prev.get("always", 0)
            or now["n"] - now["ever"] != prev.get("never", 0)
        ):
            raise ValueError("joint replay mismatch")
    for name, m in report["1927"].items():
        before = old["grid"][name + "/sides"]
        if m["joint"]["pair"] != [before["at_point"], before["votes"]]:
            raise ValueError("1927 replay mismatch")


def cutoffs(data, scores):
    """Reconstruct the applied offset once per fold and verify within-photo constancy."""
    out = {}
    for side in f.SIDES:
        offsets = scores["separate_avg"][side] - scores["separate_mid"][side]
        photos = np.array([r.photo for r in data])
        delta = []
        for photo in sorted(set(photos)):
            vals = offsets[photos == photo]
            if not np.allclose(vals, vals[0, 0], rtol=0, atol=EPS):
                raise ValueError("cutoff should be constant within photo")
            delta.append(float(vals[0, 0]))
        out[side] = dict(
            n=len(delta),
            negative=sum(x < 0 for x in delta),
            minimum=round(min(delta), 6),
            median=round(float(np.median(delta)), 6),
            maximum=round(max(delta), 6),
        )
    return out


def audit():
    cv2.setNumThreads(1)
    data, raw = f.develop()
    names, extra = f.queries()
    inputs = f.views(np.concatenate([raw, extra]))
    del raw, extra
    held = f.out_of_photo(data, inputs)
    full = f.fit(data, inputs, np.arange(len(data)), len(data) + np.arange(len(names)))
    report = {
        k: {m: census(data, values["pair"], hand) for m, values in held.items()}
        for k, hand in (("all", False), ("hand", True))
    }
    report["matched"] = matched(data, held)
    report["cutoffs"] = cutoffs(data, held)
    report["side_check"] = {
        k: side_check(data, v) for k, v in held.items() if "left" in v
    }
    clean = [
        r
        for r, keep in zip(
            data, f.outside_paired_photos(data, np.arange(len(data))), strict=True
        )
        if keep
    ]
    report["no_pair_pool"] = dict(
        photos=len({r.photo for r in clean}),
        n=len(clean),
        left=sum(r.left for r in clean),
        right=sum(r.right for r in clean),
    )
    report["1927"] = probes(names, full)
    compare_old(report)
    return report


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, indent=2))
