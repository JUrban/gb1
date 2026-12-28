"""Look for a difference without knowing which side (if either) has one."""

import json
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from typing import NamedTuple

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "106-transfer"
sys.path.insert(0, str(PREV))
import measure106 as old  # noqa: E402

f = old.f
EPS = 1e-10


def vote(a, b, strict=False):
    """+1 for first only, −1 for second only, 0 for pass. No labels."""
    if not (np.isfinite(a).all() and np.isfinite(b).all()):
        raise ValueError("missing scores")
    if strict:
        # Scores have already had the training cutoff subtracted.
        first = a.min() > EPS and b.max() < -EPS
        second = b.min() > EPS and a.max() < -EPS
    else:
        first = a.min() > b.max() + EPS
        second = b.min() > a.max() + EPS
    return int(first) - int(second)


class Trial(NamedTuple):
    photo: str
    row: tuple
    i: int
    j: int
    counts: tuple  # number with the mark on each side
    truth: tuple  # first only (+1), second only (−1), equal (0)
    calls: tuple  # as above, except 0 is abstention

    @property
    def matched(self):
        return sorted(self.counts) == [1, 2]

    @property
    def changed(self):
        """Index of the varying side on the matched comparisons."""
        return self.counts.index(1)


def trials(sites, scores, strict=False):
    groups = defaultdict(list)
    for i, t in enumerate(sites):
        groups[t.photo, t.page, t.row, t.symbol].append(i)
    for (photo, page, row, _), ids in groups.items():
        for i, j in combinations(ids, 2):
            calls = tuple(vote(scores[s][i], scores[s][j], strict) for s in f.SIDES)
            a, b = [(int(t.left), int(t.right)) for t in (sites[i], sites[j])]
            counts = tuple(x + y for x, y in zip(a, b, strict=True))
            truth = tuple(x - y for x, y in zip(a, b, strict=True))
            yield Trial(photo, (page, row), i, j, counts, truth, calls)


def support(items):
    return dict(
        n=len(items),
        photos=len({t.photo for t in items}),
        rows=len({t.row for t in items}),
        centres=len({i for t in items for i in (t.i, t.j)}),
    )


def matched(items):
    """Count outcomes when there is exactly one differing side."""
    changing = [t for t in items if t.calls[t.changed]]
    shared = [t for t in items if t.calls[1 - t.changed]]
    both = [t for t in changing if t.calls[1 - t.changed]]
    one = [t for t in items if t.calls.count(0) == 1]
    return dict(
        **support(items),
        given_side=dict(
            **support(changing),
            wins=sum(t.calls[t.changed] == t.truth[t.changed] for t in changing),
        ),
        false_on_shared=dict(**support(shared)),
        both=len(both),
        neither=len(items) - len(one) - len(both),
        exclusive=dict(
            **support(one),
            wins=sum(t.calls == t.truth for t in one),
            wrong_side=len(shared) - len(both),
            reversed=sum(t.calls[t.changed] == -t.truth[t.changed] for t in one),
        ),
    )


def census(items, sides):
    rows = [(t, k) for t in items for k in sides]
    out = {}
    for n, name in enumerate(("absent", "different", "present")):
        part = [(t, k) for t, k in rows if t.counts[k] == n]
        calls = [(t, k) for t, k in part if t.calls[k]]
        out[name] = dict(n=len(part), votes=len(calls))
        if n == 1:
            out[name]["wins"] = sum(t.calls[k] == t.truth[k] for t, k in calls)
    return out


def summarize(items):
    chosen = [t for t in items if t.matched]
    equal = [t for t in items if t.truth == (0, 0)]
    by_side = {
        s: matched([t for t in chosen if t.changed == k]) for k, s in enumerate(f.SIDES)
    }
    by_photo = []
    for photo in sorted({t.photo for t in chosen}):
        z = matched([t for t in chosen if t.photo == photo])
        by_photo.append(
            [
                z["n"],
                z["given_side"]["n"],
                z["false_on_shared"]["n"],
                z["exclusive"]["n"],
                z["exclusive"]["wins"],
            ]
        )
    return dict(
        matched=dict(all=matched(chosen), **by_side),
        # Columns: comparisons, true-side votes, shared-side votes, exclusive votes, exclusive wins.
        matched_by_photo=by_photo,
        all_pairs=support(items),
        identical=dict(
            **support(equal),
            one=sum(t.calls.count(0) == 1 for t in equal),
            both=sum(0 not in t.calls for t in equal),
        ),
        sides=dict(
            all=census(items, (0, 1)),
            left=census(items, (0,)),
            right=census(items, (1,)),
        ),
    )


def score(year, sites, models):
    result = {
        rule: summarize(list(trials(sites, models[key], strict)))
        for rule, key, strict in [
            ("rank", "separate_avg", False),
            ("straddle", "separate_mid", True),
        ]
    }
    previous = json.loads((PREV / "counts.json").read_text())["selective"][year]
    for side, ref in previous.items():
        m = result["rank"]["matched"][side]
        g = m["given_side"]
        if (
            m["n"] != ref["n"]
            or g["n"] != ref["kept"]
            or any(g[k] != ref[k] for k in ("rows", "photos", "centres", "wins"))
        ):
            raise ValueError(f"{year} {side}: study 106 replay differs")
    return result


def sites27(records):
    if any(r.point is None for r in records):
        raise ValueError("missing centre")
    return [
        f.Letter(
            old.p.photo(r.page), r.page, r.row, r.letter, r.mark.left, r.mark.right
        )
        for r in records
    ]


def evaluate(train, base, records, target):
    if len(train) != 269 or len(records) != 85 or len({t.photo for t in train}) != 17:
        raise ValueError("inventory changed")
    test = sites27(records)
    models = f.fit(
        train,
        f.views(np.concatenate([base, target])),
        np.arange(len(train)),
        len(train) + np.arange(len(test)),
    )
    return {
        "1927": score("1927", test, models),
        "1929/30": score("1929/30", train, f.out_of_photo(train, f.views(base))),
    }


def audit():
    cv2.setNumThreads(1)
    train, base = f.develop()
    records = old.c.read()
    target, _ = old.features(records)
    return evaluate(train, base, records, target)


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, indent=2))
