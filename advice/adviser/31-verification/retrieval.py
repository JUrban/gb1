"""Score a fixed spelling against different unlabelled rows. No alignment of the test row to its reference."""

import argparse
import json
from pathlib import Path

import numpy as np

from evaluate_rows import (
    ROOT,
    Verifier,
    along,
    auc,
    folds_data,
    groups,
    read,
    rotate,
    score,
)


def neighborhood(counts, k=41):
    if len(counts) < k:
        raise ValueError("too few images")
    return np.array(
        [
            sorted(
                range(len(counts)), key=lambda j: (abs(counts[j] - v), abs(i - j), j)
            )[:k]
            for i, v in enumerate(counts)
        ]
    )


def percentile(scores, col, near=None):
    query = scores[np.arange(len(col)), col, None]
    if near is not None:
        scores = np.take_along_axis(scores, near[col], axis=1)
    return ((scores < query).sum(1) + 0.5 * (scores == query).sum(1)) / scores.shape[1]


def pool(values, ns, positions, cut=False):
    """The centre of every query is defined by the emitted spelling sequence alone."""
    if sum(ns) != values.shape[1] or len(positions) != values.shape[0] or not min(ns):
        raise ValueError("missing tokens")
    begin = np.r_[0, np.cumsum(ns)[:-1]]
    out = np.empty((len(positions), len(ns)))
    ns = np.array(ns)
    for n in np.unique(ns):
        cols = np.flatnonzero(ns == n)
        delta = np.abs(positions[:, None] - (np.arange(n)[None, :] + 0.5) / n)
        nearest = delta.argmin(axis=1)
        if cut:
            out[:, cols] = values[
                np.arange(len(positions))[:, None], begin[cols] + nearest[:, None]
            ]
        else:
            mask = delta <= 0.20 + 1e-12
            mask[np.arange(len(mask)), nearest] = True
            for j in cols:
                start = begin[j]
                out[:, j] = np.max(
                    np.where(mask, values[:, start : start + n], -np.inf), axis=1
                )
    return out


def evaluate(v, x, keys, addr, proposals, cut=False):
    indices = groups(addr, keys)
    ns = list(map(len, indices))
    selected = [i for ix in indices for i in ix]
    if min(ns) == 0:
        raise ValueError("empty row")
    features = v.predict(x[selected])
    # Compute token scores for each distinct proposal just once.
    unique, inv = np.unique([r["word"] for r in proposals], return_inverse=True)
    _, letters, familiar = v.lookup(features, np.arange(len(selected)), unique)
    del features
    cols = np.array([r["row"] for r in proposals])
    positions = np.array([r["centre"] for r in proposals])
    swapped = rotate(addr, ns)
    other = np.array([swapped[i] for i in cols])
    near = neighborhood(ns)
    for key, raw in [("letter", letters), ("exact", familiar)]:
        scores = pool(raw[inv], ns, positions, cut)
        for tag, col, neighbors in [
            ("all", cols, None),
            ("local", cols, near),
            ("swap", other, near),
        ]:
            p = percentile(scores, col, neighbors)
            for r, t in zip(proposals, p, strict=True):
                r[key + "_" + tag] = float(t)
    return proposals


def requests(fold, j, words, stage):
    return [
        {
            "fold": fold,
            "row": j,
            "centre": (pos + 0.5) / len(words),
            "stage": stage,
            "word": w,
        }
        for pos, w in enumerate(words)
    ]


def experiment(data, auto):
    k, w, x, g = data
    answers, controls = [], []
    catalog = json.loads((ROOT / "config/folds.json").read_text())
    pages = {f["fold"]: set(f["pages"]) for f in catalog["folds"]}
    for f, rows in folds_data():
        addr = [tuple(t["key"]) for t, l, _ in rows]
        train = g != f
        if not {p for p, i in addr}.issubset(pages[f]) or pages[f] & set(k[train, 0]):
            raise ValueError("fold mismatch")
        v = Verifier(x[train], w[train])
        work = []
        for j, (t, l, _) in enumerate(rows):
            for stage, ans in [("text", t["best"]), ("look", l["best"])]:
                emitted = score.words(ans)
                work.extend(requests(f, j, emitted, stage))
        results = evaluate(v, auto[1], auto[0], addr, work)
        offset = 0
        for j, (t, l, _) in enumerate(rows):
            for stage, ans in [("text", t["best"]), ("look", l["best"])]:
                emitted = score.words(ans)
                same = along(score.words(t["first"]), emitted)
                labels = along(score.words(t["ref"]), emitted)
                for pos, (a, b) in enumerate(zip(same, labels, strict=True)):
                    r = results[offset]
                    if (r["stage"], r["row"], r["word"]) != (stage, j, emitted[pos]):
                        raise ValueError("wrong labels")
                    r.update(
                        known=r["word"] in v.by,
                        changed=a is None,
                        correct=b is not None,
                        key=[*addr[j], pos],
                    )
                    offset += 1
        if offset != len(results):
            raise ValueError("missing labels")
        answers.extend(results)
        # Separate positive control. Never feed these results to the reader-output analysis.
        work = []
        registered = []
        for j, ids in enumerate(groups(addr, k)):
            ref = score.words(rows[j][0]["ref"])
            if len(ids) and ref == w[ids].tolist():
                work.extend(requests(f, len(registered), ref, "reference"))
                registered.append(addr[j])
        for stage, features, keys, cut in [
            ("auto", auto[1], auto[0], False),
            ("cuts", x, k, True),
        ]:
            sample = evaluate(
                v, features, keys, registered, [dict(r) for r in work], cut
            )
            for r in sample:
                r.update(known=r["word"] in v.by, stage=stage, correct=True)
            controls.extend(sample)
        del v
    return answers, controls


def table(items):
    def stats(r):
        if not r:
            return {"n": 0}
        return {
            "n": len(r),
            "top": sum(t >= 0.90 for t in r),
            "median": round(float(np.median(r)), 4),
        }

    out = {}
    for k in [
        "letter_local",
        "letter_all",
        "letter_swap",
        "exact_local",
        "exact_all",
        "exact_swap",
    ]:
        right = [r[k] for r in items if r["correct"]]
        wrong = [r[k] for r in items if not r["correct"]]
        out[k] = {
            "right": stats(right),
            "wrong": stats(wrong),
            "auc": auc([r["correct"] for r in items], [r[k] for r in items]),
        }
    return out


def summarize(rows, controls):
    def group(part):
        return {
            "total": table(part),
            "known": table([r for r in part if r["known"]]),
            "unseen": table([r for r in part if not r["known"]]),
        }

    results = {
        k: group([r for r in controls if r["stage"] == k]) for k in ["auto", "cuts"]
    }
    for stage in ["text", "look"]:
        edits = [r for r in rows if r["stage"] == stage and r["changed"]]
        results[stage] = group(edits)
        results[stage]["fold"] = {
            str(f): group([r for r in edits if r["fold"] == f]) for f in range(3)
        }
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("search")
    p.add_argument("extra")
    p.add_argument("auto")
    p.add_argument("--local", type=Path)
    opt = p.parse_args()
    with np.load(opt.auto) as a:
        results, controls = experiment(read(opt.search, opt.extra), (a["keys"], a["x"]))
    if opt.local:
        if opt.local.resolve().is_relative_to(ROOT):
            raise ValueError("keep suggestions outside the checkout")
        opt.local.write_text(json.dumps(results))
    print(json.dumps(summarize(results, controls), indent=2))
