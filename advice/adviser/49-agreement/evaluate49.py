"""Evaluate frozen row offers. Report counts only."""

import argparse
import json
from collections import Counter
from pathlib import Path

from search49 import archive, eligible, snapshot


def distance(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(cur[j - 1] + 1, prev[j] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def options(ref, hyp, w):
    """Test the best insertion and replacement separately. Both can work."""
    old = distance(ref, hyp)
    if w not in ref or not old:
        return False, False
    return tuple(
        any(
            distance(ref, hyp[:i] + [w] + hyp[i + drop :]) < old
            for i in range(len(hyp) + 1 - drop)
        )
        for drop in (0, 1)
    )


def counts(items, refs, side, coverage):
    out = Counter()
    for r in items:
        ref = refs[tuple(r["key"])]
        a, b = r[side], r["sonnet"]
        x, y = distance(ref, a), distance(ref, b)
        absent = set(ref) - set(a) - set(b)
        wanted = {w for w in absent if eligible(w)}
        a1 = wanted.intersection(r["first"])
        indexed = wanted.intersection(coverage[str(r["fold"])])
        voted = wanted.intersection(v["word"] for v in r["votes"])
        if not voted <= indexed:
            raise ValueError("impossible vote")
        out.update(
            rows=1,
            words=len(ref),
            left=x,
            right=y,
            between=distance(a, b),
            first=distance(ref, r["first"]),
            bad_left=int(x > 0),
            bad_right=int(y > 0),
            shared_absent=len(absent),
            eligible=len(wanted),
            rows_missing=int(bool(wanted)),
            gallery=len(indexed),
            voted=len(voted),
            in_first=len(a1),
            voted_new=len(voted - a1),
            first_saves=sum(any(options(ref, a, w)) for w in a1),
            first_win_rows=int(any(any(options(ref, a, w)) for w in a1)),
        )
    return dict(out)


def ranking(items, side, arm):
    have = [r for r in items if r[arm][side] is not None]
    return sorted(
        have,
        key=lambda r: (-r[arm][side]["strength"], r["key"], r[arm][side]["component"]),
    )


def assess(items, refs, side, arm):
    out = Counter()
    for r in items:
        s = r[arm][side]
        ref = refs[tuple(r["key"])]
        left, right = r[side], r["sonnet"]
        w = s["word"]
        if w in left or w in right or not eligible(w):
            raise ValueError("invalid offer")
        insert, replace = options(ref, left, w)
        win = insert or replace
        agreed = left == right
        out.update(
            offers=1,
            on_agreement=int(agreed),
            on_bad_left=int(ref != left),
            new=int(w not in r["first"]),
            hits=int(w in ref),
            win=int(win),
            win_on_agreement=int(win and agreed),
            win_on_three=int(win and agreed and r["first"] == left),
            win_new=int(win and w not in r["first"]),
            insert=int(insert),
            replace=int(replace),
        )
    return dict(out)


def tabulate(data, refs, side):
    rows = data["records"]
    agreed = [r for r in rows if r[side] == r["sonnet"]]
    groups = {
        "all": rows,
        "agreed": agreed,
        "including_first": [r for r in agreed if r[side] == r["first"]],
        "excluding_first": [r for r in agreed if r[side] != r["first"]],
        **{f"fold{f}_agreed": [r for r in agreed if r["fold"] == f] for f in (0, 1)},
    }
    queues = {}
    for arm in ("ink", "control"):
        result = {}
        for name, items in (("all", rows), ("agreed", agreed)):
            ranked = ranking(items, side, arm)
            result[name] = assess(ranked, refs, side, arm)
            result[name + "_20"] = assess(ranked[:20], refs, side, arm)
        queues[arm] = result
    return {
        "sample": {
            name: counts(items, refs, side, data["coverage"])
            for name, items in groups.items()
        },
        **queues,
    }


def report(data, refs):
    records = data["records"]
    addresses = [tuple(r["key"]) for r in records]
    if addresses != sorted(refs):
        raise ValueError("unpaired rows")
    return {
        "components": sum(r["components"] for r in records),
        "majorities_length_three_plus": sum(len(r["votes"]) for r in records),
        **{side: tabulate(data, refs, side) for side in ("text", "image")},
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("gallery", type=Path)
    ap.add_argument("census", type=Path)
    ap.add_argument("frozen", type=Path)
    opt = ap.parse_args()
    frozen = opt.frozen.read_text(encoding="utf8")
    cases, _ = archive()
    if snapshot(cases, opt.gallery, opt.census) != frozen:
        raise ValueError("failed to replay frozen rows")
    _, references = archive(scoring=True)
    print(json.dumps(report(json.loads(frozen), references), indent=2))
