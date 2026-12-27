"""Find Bernays's insertion signs by example. No row or language features."""

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [
    str(HERE.parent / "14-reread"),
    str(HERE.parent / "86-place"),
    str(ROOT / "src"),
]
from geometry import from_original  # noqa: E402
from ink import darkness, ink_mask  # noqa: E402
from score86 import normalize  # noqa: E402
from signs86 import compare  # noqa: E402

RESERVED = {25, 45, 64, 85, 91, 113}
# Study 50 strip origin + selected ink point on the rectified image.
ANCHORS = {
    "62.15": (62, 181 + 54, 1634 + 140),
    "28.17": (28, 81 + 1609, 2242 + 106),
    "28.22": (28, 81 + 1890, 2242 + 504),
    "66.25": (66, 635 + 1162, 2609 + 125),
}
# Exploratory only: the cosine lists led to the documented 3 -> 5 insertion.
POST = {"03.18": (3, 123 + 1725, 2593 + 150), "05.01": (5, 147 + 47, 44 + 151)}
METHODS = ("chamfer", "cosine")


def manifest():
    data = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    pages = {rec["page"]: rec for rec in data if rec["page"] not in RESERVED}
    if set(pages) != set(range(1, 126)) - RESERVED:
        raise ValueError("unexpected development inventory")
    return pages


def regions(rgb):
    binary = ink_mask(darkness(rgb))
    _, labels, stats, _ = cv2.connectedComponentsWithStats(binary)
    for i in range(1, len(stats)):
        x, y, w, h, area = map(int, stats[i])
        if 12 <= w <= 220 and 12 <= h <= 220 and area >= 60:
            yield (x, y, w, h), labels[y : y + h, x : x + w] == i


def distance2(x, y, box, mask):
    a, b, _, _ = box
    v, u = np.nonzero(mask)
    return int(np.min((u + a - x) ** 2 + (v + b - y) ** 2))


def anchors(pages, points=ANCHORS):
    out = {}
    for p in sorted({r[0] for r in points.values()}):
        items = list(regions(from_original(pages[p])))
        for k, (page, x, y) in points.items():
            if p != page:
                continue
            box, mask = min(items, key=lambda z: (distance2(x, y, *z), z[0]))
            out[k] = ((p, *box), distance2(x, y, box, mask), normalize(mask))
    return out


def scan(job):
    record, model = job
    p = record["page"]
    if p in RESERVED:
        raise ValueError("reserved")
    out = []
    for box, mask in regions(from_original(record)):
        sample = normalize(mask)
        out.append(
            ((p, *box), {k: compare(sample, v) for k, (_, _, v) in model.items()})
        )
    return out


def rankings(rows, model, idx):
    """Exclude self only. Use coordinates to break ties at six decimal places."""
    tables = {}
    for name, (query, _, _) in model.items():
        order = sorted((round(s[name][idx], 6), key) for key, s in rows if key != query)
        if len(order) != len(rows) - 1:
            raise ValueError(f"missing or repeated anchor {name}")
        hits = {}
        for dest, (target, _, _) in model.items():
            if name == dest:
                continue
            local = [r for r in order if r[1][0] == target[0]]
            match = next(r for r in local if r[1] == target)
            hits[dest] = {
                "page_rank": local.index(match) + 1,
                "page_total": len(local),
                "rank": order.index(match) + 1,
                "distance": match[0],
            }
        tables[name] = {"hits": hits, "top10": order[:10]}
    return tables


def run(workers, extra=False):
    pages = manifest()
    model = anchors(pages, ANCHORS | POST if extra else ANCHORS)
    jobs = [(rec, model) for p, rec in sorted(pages.items())]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = [row for block in pool.map(scan, jobs) for row in block]
    return {
        "pages": len(pages),
        "components": len(rows),
        "anchors": {k: {"box": b, "distance2": d} for k, (b, d, _) in model.items()},
        **{m: rankings(rows, model, i) for i, m in enumerate(METHODS)},
    }


def emit(results):
    """One inventory line followed by one line per query and distance."""
    print(
        json.dumps(
            {k: v for k, v in results.items() if k not in METHODS}, sort_keys=True
        )
    )
    for method in METHODS:
        for key, record in sorted(results[method].items()):
            print(json.dumps(dict(query=key, method=method, **record), sort_keys=True))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--extra", action="store_true")
    args = ap.parse_args()
    emit(run(args.workers, args.extra))
