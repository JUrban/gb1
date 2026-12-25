"""Evaluate saved 1929/30 development rows only. Run locally."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

from menus import propose

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "28-families"))
from evaluate import ROOT, folds_data, read, score


def pool_of(t, l):
    return set().union(
        *(
            score.words(s)
            for s in [t["first"], t["strict"], t["best"], l["strict"], l["best"]]
        )
    )


def evaluate(data, auto_path):
    with np.load(auto_path) as f:
        auto = f["keys"], f["x"]
        expected = [tuple(k) for k in f["rows"].tolist()]
    keys, features = auto
    if (
        len(set(map(tuple, keys))) != len(keys)
        or len(features) != len(keys)
        or not set(map(tuple, keys[:, :2])).issubset(expected)
        or not np.isfinite(features).all()
    ):
        raise ValueError("invalid unlabelled features")
    catalog = json.loads((ROOT / "config/folds.json").read_text())
    pages = {r["fold"]: set(r["pages"]) for r in catalog["folds"]}
    out = []
    for fold, rows in folds_data():
        addresses = [tuple(t["key"]) for t, l, _ in rows]
        if any(k[0] not in pages[fold] for k in addresses):
            raise ValueError("fold mismatch")
        pools = [pool_of(t, l) for t, l, _ in rows]
        proposals, known, novel = propose(fold, addresses, pools, data, auto)
        for rec, (t, l, _), pool in zip(proposals, rows, pools, strict=True):
            reference = score.words(t["ref"])
            absent = [w for w in reference if w not in pool]
            rec.update(
                n=len(reference),
                missing=absent,
                known=[w for w in absent if w in known],
                novel=[w for w in absent if w in novel],
            )
            out.append(rec)
    if [r["row"] for r in out] != expected or len(set(expected)) != len(out):
        raise ValueError("check image addresses")
    return out


def summarize(records):
    def readout(name):
        def found(r):
            return [w for w in r["missing"] if w in r["choices"][name]]

        hits = [found(r) for r in records]
        flat = [w for h in hits for w in h]
        return {
            "offers": sum(len(r["choices"][name]) for r in records),
            "hits": len(flat),
            "pairs": sum(len(set(h)) for h in hits),
            "rows": sum(bool(h) for h in hits),
            "types": len(set(flat)),
            "novel": sum(
                w in r["novel"] for r, h in zip(records, hits, strict=True) for w in h
            ),
        }

    stats = {m: readout(m) for m in records[0]["choices"]}
    return dict(
        rows=len(records),
        empty_auto=sum(not r["automatic"] for r in records),
        empty_labelled=sum(not r["labelled"] for r in records),
        **{k: sum(len(r[k]) for r in records) for k in ["missing", "known", "novel"]},
        reference=sum(r["n"] for r in records),
        metrics=stats,
    )


def changes(records, a, b):
    return [
        [*r["row"], i, int(w in r["choices"][b])]
        for r in records
        for i, w in enumerate(r["missing"])
        if (w in r["choices"][a]) != (w in r["choices"][b])
    ]


def report(records):
    return {
        "all": summarize(records),
        "fold": {
            str(f): summarize([r for r in records if r["fold"] == f])
            for f in sorted({r["fold"] for r in records})
        },
        "changes": {
            b + "_vs_" + a: changes(records, a, b)
            for a, b in [
                ("auto_known", "auto_merged"),
                ("auto_merged", "auto_plus"),
                ("text", "auto_plus"),
                ("swap_plus", "auto_plus"),
            ]
        },
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("search")
    p.add_argument("extra")
    p.add_argument("auto")
    p.add_argument("--local", help="optional path outside checkout for private records")
    args = p.parse_args()
    records = evaluate(read(args.search, args.extra), args.auto)
    if args.local:
        if Path(args.local).resolve().is_relative_to(ROOT):
            raise ValueError("keep private tables outside this checkout")
        with open(args.local, "w") as f:
            json.dump(records, f)
    print(json.dumps(report(records), indent=2))
