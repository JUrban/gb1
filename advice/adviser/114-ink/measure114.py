"""Compare anonymous lowercase signs with the labels of two original readers."""

import json
from collections import Counter
from itertools import product

import cv2
import numpy as np

import sites114 as s

f = s.photos.f
MID = f.CENTRE
BANDS = ("centre", "sides")


def coordinates(items):
    rows = [line.split() for line in (s.HERE / "points.txt").read_text().splitlines()]
    points = {code: (int(x), int(y)) for code, x, y in rows}
    if (
        len(rows) != len(items)
        or len(points) != len(rows)
        or set(points) != {t.code for t in items}
    ):
        raise ValueError("point inventory changed")
    return points


def island(gray, x, y):
    """Largest enclosed patch of light paper near the centre."""
    crop = gray[y - 40 : y + 40, x - 40 : x + 40]
    if crop.shape != (80, 80):
        raise ValueError("truncated window")
    _, binary = cv2.threshold(crop, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
    _, _, stats, centers = cv2.connectedComponentsWithStats(binary, connectivity=4)
    return max(
        (
            int(area)
            for (lft, top, w, h, area), (cx, cy) in zip(
                stats[1:], centers[1:], strict=True
            )
            if lft > 0
            and top > 0
            and lft + w < 80
            and top + h < 80
            and (cx - 40) ** 2 + (cy - 40) ** 2 <= 18**2
        ),
        default=0,
    )


def descriptor(gray, x, y):
    patches = [f.v.features(gray, x + dx, y + dy) for dx, dy in f.OFFSETS]
    return {
        key: f.v.unit(np.stack([p[key] for p in patches])[f.WINDOWS].mean(axis=1))
        for key in BANDS
    }


def extract(items):
    points = coordinates(items)
    pixels, areas = {}, {}
    cv2.setNumThreads(1)
    for name in sorted({t.leaf for t in items}):
        gray = cv2.cvtColor(s.photos.camera(name), cv2.COLOR_RGB2GRAY)
        for t in items:
            if name != t.leaf:
                continue
            x, y = points[t.code]
            pixels[t] = descriptor(gray, x, y)
            if t.base == "a":
                areas[t] = np.array(
                    [island(gray, x + dx, y + dy) for dx, dy in f.v.OFFSETS]
                )
    return pixels, areas


def vote(probe, labels, pixels, key, allow_same=False):
    """+1 for Fraktur, -1 for Latin. Refuse one-sided pools."""
    pools = [
        [
            e
            for e, style in labels.items()
            if e.base == probe.base
            and e != probe
            and style == label
            and (allow_same or e.photo != probe.photo)
        ]
        for label in (False, True)
    ]
    if not all(pools):
        return None
    refs = [np.mean([pixels[e][key][MID] for e in bank], axis=0) for bank in pools]
    delta = pixels[probe][key] @ (refs[1] - refs[0])
    return np.where(abs(delta) <= 1e-10, 0, np.sign(delta)).astype(int)


def counts(probes, votes, truth=None):
    out = dict(unsupported=0, tie=0)
    names = ("wrong", "right") if truth is not None else ("Latin", "Fraktur")
    for name in names:
        out[name] = out[name + "_stable"] = 0
    for t in probes:
        a = votes[t]
        if a is None:
            out["unsupported"] += 1
        elif a[MID] == 0:
            out["tie"] += 1
        else:
            side = bool(a[MID] > 0)
            name = names[int(side == truth[t] if truth is not None else side)]
            out[name] += 1
            out[name + "_stable"] += int(np.all(a == a[MID]))
    return out


def variants(labels):
    by_pair = sorted({e.pair for e in labels})
    for bits in product((False, True), repeat=len(by_pair)):
        flip = dict(zip(by_pair, bits, strict=True))
        yield {e: b ^ flip[e.pair] for e, b in labels.items()}


def validation(labels, pixels, key):
    def trial(assigned):
        votes = {e: vote(e, assigned, pixels, key) for e in assigned}
        return counts(assigned, votes, assigned)

    trials = [trial(assigned) for assigned in variants(labels)]
    return dict(
        original=trials[0],
        histogram=Counter(x["right"] for x in trials),
        complete_histogram=Counter(x["right"] for x in trials if not x["unsupported"]),
        with_missing=sum(x["unsupported"] > 0 for x in trials),
        with_ties=sum(x["tie"] > 0 for x in trials),
    )


def same_formula(labels, neighbors, shape):
    files = s.src.files27()
    tally = Counter()
    for t in neighbors:
        (e,) = [
            r
            for r in labels
            if (r.leaf, r.row, r.word, r.pos) == (t.leaf, t.row, t.word, t.pos - 3)
        ]
        ((_, a, b),) = [p for p in s.words(files, t.leaf, t.row) if p[0] == t.word]
        if (
            a != b
            or tuple(s.src.plain_letters(a)) != t.plain
            or labels[e] != a[e.pos].startswith("FR")
        ):
            raise ValueError("paired formula mismatch")
        tally["pairs"] += 1
        tally["archive_contrast"] += int(a[e.pos] != a[t.pos])
        tally["shape_contrast"] += int(shape[e][MID] != shape[t][MID])
        tally["both_match_archive"] += int(
            all((shape[r][MID] > 0) == a[r.pos].startswith("FR") for r in [e, t])
        )
        tally["both_match_at_all_shifts"] += int(
            all(np.all((shape[r] > 0) == a[r.pos].startswith("FR")) for r in [e, t])
        )
    return dict(tally, photos=len({r.photo for r in neighbors}))


def report():
    items, summary = s.sample()
    neighbors = list(s.neighbors(items))
    checks = s.checks()
    pixels, areas = extract(items + neighbors + checks)
    labels = {t: t.fraktur for t in items if t.group == "example"}
    a = {e: b for e, b in labels.items() if e.base == "a"}
    if len(a) != 8 or len(set(e.pair for e in a)) != 4 or len(neighbors) != 3:
        raise ValueError("unexpected sample")
    summary["example_a_photos"] = len({t.photo for t in a})
    results = {key: validation(a, pixels, key) for key in BANDS}
    shapes = {t: np.where(size >= 30, -1, 1) for t, size in areas.items()}

    def after_eq(t):
        return t.pos > 0 and t.plain[t.pos - 1] == "="

    extra = dict(
        island=counts(a, shapes, a),
        after_equals_right=sum(b == after_eq(t) for t, b in a.items()),
        neighbors=same_formula(a, neighbors, shapes),
    )
    pairs, pool = s.c.review_candidates()
    used = {(e.leaf, e.row) for p in pairs for e in p}
    others = [e for e in pool if e.base == "a" and (e.leaf, e.row) not in used]
    neg = dict(
        remaining=len(others),
        remaining_Fraktur=sum(e.fraktur for e in others),
        after_equals=len(checks),
        photos=len({t.photo for t in checks}),
        same_photo_sites=sum(any(t.photo == r.photo for r in a) for t in checks),
    )
    comparison = {key: {t: vote(t, a, pixels, key) for t in checks} for key in BANDS}
    comparison["island"] = shapes
    truth = {t: t.fraktur for t in checks}
    separate = [t for t in checks if all(t.photo != r.photo for r in a)]
    for key, choices in comparison.items():
        neg[key] = dict(
            all=counts(checks, choices, truth),
            separate_photos=counts(separate, choices, truth),
        )
    extra["checks"] = neg
    panels = {}
    for group, letter in (("dispute", "a"), ("dispute", "b"), ("control", "z")):
        rows = [t for t in items if t.group == group and t.base == letter]
        bank = [e for e in labels if e.base == letter]
        panel = dict(
            photographs=len({t.photo for t in rows}),
            shared_photo_comparisons=sum(
                e.photo == t.photo for e in bank for t in rows
            ),
            possible_comparisons=len(bank) * len(rows),
        )
        for key in BANDS:
            votes = {
                t: vote(t, labels, pixels, key, allow_same=group == "control")
                for t in rows
            }
            panel[key] = counts(rows, votes)
        if letter == "a":
            panel["island"] = counts(rows, shapes)
            panel["after_equals"] = sum(after_eq(t) for t in rows)
        panels[group + "_" + letter] = panel
    return dict(
        sample=summary, other_photo_a=results, exploratory_a=extra, associations=panels
    )


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
