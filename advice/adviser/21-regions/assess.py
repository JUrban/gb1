"""One-way evaluation on seven more pages, plus two development cases."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from locate import inspect
from selected import EXTRA

from reconstruct import PAGES  # isort: skip

HERE = Path(__file__).parent
KEYS = ("top", "stroke", "shared", "joint")


def compact(r):
    picks = {"top": [0, r["size"][1] // 4]}
    for k in KEYS[1:]:
        pick = r[k]["pick"]
        picks[k] = pick["span"] if pick else None
    return {
        "size": r["size"],
        "rows": r["rows"],
        "scale": r["scale"],
        "picks": picks,
        "oversize": [r["stroke"]["cues"][i]["box"] for i in r["stroke"]["oversize"]],
        "counts": {k: len(r[k]["cues"]) for k in KEYS[1:]},
    }


def page(file):
    return int(file.stem[1:]), compact(inspect(file)[1])


def hits(start, marks, pad):
    if start is None:
        return 0
    return sum(
        start <= max(0, lo - pad) and start + 700 >= min(2800, hi + pad)
        for lo, hi in marks
    )


def count(pages, marks, group, pad=0):
    eligible = 0
    totals = dict.fromkeys(KEYS, 0)
    upper = 0
    expectation = 0
    for p, r in marks.items():
        targets = [(a, b) for a, b, k, *_ in r if k == group]
        if pages[p]["size"][1] != 2800:
            raise ValueError("unexpected height")
        eligible += len(targets)
        for k, span in pages[p]["picks"].items():
            if span and span[1] - span[0] != 700:
                raise ValueError("budget changed")
            totals[k] += hits(span[0] if span else None, targets, pad)
        ref = [hits(start, targets, pad) for start in range(2101)]
        upper += max(ref)
        expectation += sum(ref) / len(ref)
    return {
        "marks": eligible,
        "possible": upper,
        "uniform": round(expectation, 3),
        "hits": totals,
    }


def evaluate(pages):
    dev = {20: [[0, 390, "large"]], 21: [[300, 675, "large"]]}
    raw = json.loads((HERE / "marks.json").read_text())
    marks = {
        int(p): [(x * 10 / 3, y * 10 / 3, t) for x, y, t, _ in v]
        for p, v in raw.items()
    }
    assert set(marks) == set(EXTRA)
    out = {}
    for name, q in [
        ("development", dev),
        ("extra", marks),
        ("all", {p: [] for p in pages}),
    ]:
        stats = {
            "sent": {k: sum(pages[p]["picks"][k] is not None for p in q) for k in KEYS},
            "pages": len(q),
        }
        if name != "all":
            for group in ("large", "small", "uncertain"):
                stats[group] = count(pages, q, group)
            for margin in (-40, 40):
                stats[f"large{margin:+}"] = count(pages, q, "large", margin)
        out[name] = stats
    return {**out, "geometry": pages}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("first", type=Path)
    ap.add_argument("extra", type=Path)
    ap.add_argument("--jobs", type=int, default=1)
    args = ap.parse_args()
    files = [
        (args.first if p in PAGES else args.extra) / f"p{p:03d}.png"
        for p in (*PAGES, *EXTRA)
    ]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        result = evaluate(dict(pool.map(page, files)))
    print(json.dumps(result, indent=2))
