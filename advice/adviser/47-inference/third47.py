"""Follow the third low loop, retaining the rival word's entire small group."""

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

from signs47 import FOCUS, OUT, ROOT, VIEWS, distinct, gallery, loc


def approximate():
    """Two further 'allein' boxes have hand~ alignment. Use only as extra queries."""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "17-boundaries"))
    from complete import variants
    from wider import build_page

    want = {(23, 22, 10), (24, 8, 5)}
    rows = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    sources = {
        r["page"]: r
        for r in json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    }
    with (ROOT / "transcription/occurrences.tsv").open() as f:
        boxes = {
            key: r["bbox"]
            for r in csv.DictReader(f, delimiter="\t")
            if (key := tuple(map(int, (r["page"], r["line"], r["word"])))) in want
            and r["alignment"] == "hand~"
            and r["norm"] == "allein"
        }
    if set(boxes) != want or any(k[0] in OUT for k in want):
        raise ValueError("check approximate indices")
    for key in sorted(want):
        p = key[0]
        job = (sources[p], rows[f"{p:03d}"]["rows"], [(key, boxes[key])])
        [(k, original)] = build_page(job)
        _, [(k2, _, features)], _ = variants(job)
        if (
            k != key
            or k2 != key
            or any(x is None or not np.isfinite(x).all() for x in features[2:])
        ):
            raise ValueError("incomplete approximate query")
        yield key, [features[3], original, features[2]]


def run(search, extra):
    keys, labels, folds, doubts, views, _ = gallery(search, extra)
    queries = [
        i
        for i, w in enumerate(labels)
        if w in ("allein", "sowohl") or keys[i] in [(10, 13, 1), (10, 8, 1)]
    ]
    fixed = len(keys)
    extra_queries = dict(approximate())
    for key in extra_queries:
        queries.append(len(keys))
        keys.append(key)
        labels.append("allein")
    rivals = {(10, 13, 0): (38, 14, 2), (38, 14, 2): (10, 13, 0)}
    result = {}
    for i in queries:
        word = labels[i]
        out = {"index": word, "alignment": "hand" if i < fixed else "hand~"}
        for pos, (view, x) in enumerate(zip(VIEWS, views, strict=True)):
            query = x[i] if i < fixed else extra_queries[keys[i]][pos]
            sim = x @ query / 2
            ranked = [
                j
                for j in np.argsort(-sim, kind="stable")
                if folds[keys[j][0]] != folds[keys[i][0]] and keys[j] not in doubts
            ]

            def describe(j, sim=sim):
                return [loc(keys[j]), labels[j], round(float(sim[j]), 6)]

            means = {}
            for name in ("also", word):
                choices = distinct([j for j in ranked if labels[j] == name], keys)
                means[name] = [
                    len(choices),
                    round(float(np.mean(sim[choices], dtype=np.float64)), 6)
                    if choices
                    else None,
                ]
            out[view] = {"mean_by_distinct_page": means}
            # Post hoc, hide just the reciprocal neighbour. The remaining
            # gallery includes every other eligible word on that same page.
            if keys[i] in rivals:
                outside = [j for j in ranked if keys[j] != rivals[keys[i]]]
                out[view]["without_other_query"] = [
                    describe(j) for j in distinct(outside, keys)
                ]
            if view == "remove":
                out[view]["top"] = [describe(j) for j in distinct(ranked, keys, 5)]
                out[view]["to_three_queries"] = [describe(keys.index(k)) for k in FOCUS]
        result[loc(keys[i])] = out
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("search", type=Path)
    parser.add_argument("extra", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.search, args.extra), indent=2, ensure_ascii=False))
