"""Recognize letter bodies across scans, once without context and once with it."""

import itertools
import json
import sys
from pathlib import Path

import numpy as np

from moods import FIGURES, TABLES, TRIPLES, valid

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "24-lists"))
from lists import ROOT, prepare, shape
from order import from_original

IDS = {
    1: [47, 49, 51, 57, 60, 61, 77, 80, 83, 86, 87, 88],
    2: [149, 153, 154, 163, 164, 166, 173, 172, 174, 184, 186, 187],
    3: [6, 13, 14, 18, 19, 20, 23, 24, 25, 26, 27, 28],
}
PAGES = {1: 49, 2: 49, 3: 50}
# Exploratory extension only. Never include these in another group's gallery.
LATER = [83, 84, 85, 182, 184, 183, 190, 189, 191]
FOUR = {4: ["AEE", "EIO", "IAI"]}


def visual():
    manifest = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    labels = {}
    body = {}
    for rec in manifest:
        if rec["page"] in PAGES.values():
            p = prepare(from_original(rec))
            for f, page in PAGES.items():
                if rec["page"] == page:
                    body[f] = np.stack([shape(p, j) for j in IDS[f]])
                    labels[f] = "".join(TABLES[f])
            if rec["page"] == 50:
                body[4] = np.stack([shape(p, j) for j in LATER])
    result = {}
    for f, page in (PAGES | {4: 50}).items():
        others = [g for g, v in PAGES.items() if v != page]
        gallery = np.concatenate([body[g] for g in others])
        key = np.array(list("".join(labels[g] for g in others)))
        sim = body[f] @ gallery.T
        result[f] = [
            {ch: round(float(r[key == ch].max()), 6) for ch in "AEIO"} for r in sim
        ]
    return result


def choose(scores, fig=None, distinct=False, req="", raw=False):
    """Integer millionths for a deterministic tie break."""
    values = [
        {
            triple: sum(round(c[k] * 1e6) for k, c in zip(triple, scores[i : i + 3]))
            for triple in TRIPLES
        }
        for i in range(0, len(scores), 3)
    ]

    def best(options):
        return tuple(min((-d[w], w) for w in options)[1] for d in values)

    if raw:
        return best(TRIPLES)
    options = [valid(f, req) for f in (FIGURES if fig is None else [fig])]
    if not distinct:
        return best(set().union(*options))
    feasible = itertools.chain.from_iterable(
        itertools.permutations(s, len(values)) for s in options
    )
    return min(
        (-sum(d[w] for w, d in zip(assignment, values)), assignment)
        for assignment in feasible
    )[1]


def assess(s, reference=TABLES):
    out = {}
    for label, known, block, req in [
        ("bodies", False, False, ""),
        ("row", False, False, ""),
        ("row+figure", True, False, ""),
        ("table", False, True, ""),
        ("table+figure", True, True, ""),
        ("table+figure+existence", True, True, "SMP"),
    ]:
        pred = {
            f: choose(s[f], f if known else None, block, req, label == "bodies")
            for f in reference
        }
        pairs = [(u, v) for f in reference for u, v in zip(pred[f], reference[f])]
        out[label] = {
            "letters": sum(x == y for u, v in pairs for x, y in zip(u, v)),
            "rows": sum(u == v for u, v in pairs),
            "tables": [" ".join(pred[f]) for f in reference],
        }
    return out


if __name__ == "__main__":
    s = visual()
    print(json.dumps({"scores": s, "read": assess(s), "IV": assess(s, FOUR)}, indent=2))
