"""After retrieval, check which labeled word, if any, the winning signs cover."""

import argparse
import csv
import itertools
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from echoes import objects
from experiment import ROOT, candidates, evaluate, inputs, load, prepare, rows


def boxes(named):
    result = defaultdict(dict)
    with (ROOT / "transcription/occurrences.tsv").open() as f:
        for record in csv.DictReader(f, delimiter="\t"):
            p, r, w = [int(record[k]) for k in ("page", "line", "word")]
            key = p, r
            if key not in named or w not in named[key]:
                continue
            if (
                record["norm"] != named[key][w]
                or record["alignment"] != "hand"
                or w in result[key]
            ):
                raise ValueError("unexpected label")
            x, _, u, _ = map(int, record["bbox"].split(","))
            result[key][w] = x, u
    if any(set(result[a]) != set(words) for a, words in named.items()):
        raise ValueError("missing box")
    return result


def winning(q, g, vectors, n):
    if min(len(q), len(g)) < n:
        raise ValueError("bad choice")
    sim = vectors[q] @ vectors[g].T
    h, w = len(q) - n + 1, len(g) - n + 1
    s = sum(sim[d : d + h, d : d + w] for d in range(n)) / n
    i, j = np.unravel_index(s.argmax(), s.shape)
    return list(zip(q[i : i + n], g[j : j + n], strict=True))


def locations(keys, indices, bounds):
    out = []
    for i in indices:
        centre = (keys[i, 4] + keys[i, 6]) / 2
        out.append({j for j, (left, right) in bounds.items() if left <= centre < right})
    return out


def pairs(q, g):
    for i, words in enumerate(itertools.pairwise(q)):
        if max(map(len, words)) < 5:
            continue
        for j in g:
            if words == (g[j], g.get(j + 1)):
                yield i, j


def matched(a, gj, aligned):
    return {d for d in (0, 1) if any(a[d] in u and gj + d in v for u, v in aligned)}


def table(queries, named, geo, idx, keys, vectors, qrows, grows, method, n):
    hit = evaluate(queries, idx, method)
    g = list(named)
    total = defaultdict(set)
    data = []
    for i, (address, (first, pool, ref)) in enumerate(queries.items()):
        if i not in rows(hit[2, "all"]):
            continue
        total["hit"].add(i)
        registered = address in named and ref == [
            named[address][w] for w in sorted(named[address])
        ]
        if registered:
            total["registered"].add(i)
        for j in method[i]:
            source = g[j]
            found = list(pairs(ref, named[source]))
            if not found:
                continue
            win = winning(qrows[i], grows[j], vectors, n)
            qassign = (
                locations(keys, [a for a, b in win], geo[address])
                if registered
                else [set() for a, b in win]
            )
            gassign = locations(keys, [b for a, b in win], geo[source])
            both = list(zip(qassign, gassign, strict=True))
            if registered and any(len(x) > 1 for x in qassign + gassign):
                total["ambiguous"].add(i)
            unique = [(a, b) for a, b in both if len(a) == 1 and len(b) == 1]
            for qi, gj in found:
                left = sorted(named[address])[qi] if registered else qi
                right = sorted(named[address])[qi + 1] if registered else qi + 1
                # Query IDs may have gaps in the indexed sequence.
                a = [left, right]
                direct = matched(a, gj, both)
                strict = matched(a, gj, unique)
                if direct:
                    total["weak"].add(i)
                if strict:
                    total["weak_unique"].add(i)
                if len(direct) == 2:
                    total["strong"].add(i)
                if len(strict) == 2:
                    total["strong_unique"].add(i)
                for d in (0, 1):
                    pos = qi + d
                    word = ref[pos]
                    if word in first:
                        continue
                    for k, missing in [("first", True), ("five", word not in pool)]:
                        if not missing:
                            continue
                        total[k].add((i, pos))
                        if registered:
                            total[k + "_registered"].add((i, pos))
                        if d in direct:
                            total[k + "_direct"].add((i, pos))
                        if d in strict:
                            total[k + "_unique"].add((i, pos))
                    data.append(
                        {
                            "row": list(address),
                            "position": pos,
                            "example": list(source),
                            "pair": [qi, gj],
                            "registered": registered,
                            "after_five": word not in pool,
                            "direct": d in direct,
                            "unique": d in strict,
                            "both": len(direct) == 2,
                            "aligned": [
                                [int(keys[b, 3]), int(keys[c, 3])] for b, c in win
                            ],
                        }
                    )
    for k in ["first", "five"]:
        if total[k] != hit[2, k]:
            raise ValueError("disagreements in missing word count")
    return {
        "rows": {
            k: len(total[k])
            for k in (
                "hit",
                "registered",
                "weak",
                "strong",
                "ambiguous",
                "weak_unique",
                "strong_unique",
            )
        },
        "misses": {
            k + s: {"rows": len(rows(total[k + s])), "positions": len(total[k + s])}
            for k in ("first", "five")
            for s in ("", "_registered", "_direct", "_unique")
        },
        "cases": data,
    }


def run(gallery, inventory, local):
    folds, named, queries = inputs(gallery)
    q, g = list(queries), list(named)
    methods = json.loads(local.read_text())
    geo = boxes(named)
    idx = prepare(named)
    keys, vectors = load(inventory)
    qrows = objects(keys, q, 1)
    grows = objects(keys, g, 1)
    out = {}
    for tag in ("other_folds", "other_pages"):
        ok = candidates(q, g, folds, tag == "other_pages")
        out[tag] = {}
        for n in (2, 3):
            k = f"component_{n}"
            method = methods[tag][k]
            if any(
                len(set(m)) != len(m)
                or len(m) > 3
                or any(j < 0 or not ok[i, j] for j in m)
                for i, m in enumerate(method)
            ):
                raise ValueError("unexpected menu")
            out[tag][k] = table(
                queries, named, geo, idx, keys, vectors, qrows, grows, method, n
            )
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for arg in ("gallery", "inventory", "local"):
        p.add_argument(arg, type=Path)
    opt = p.parse_args()
    print(json.dumps(run(opt.gallery, opt.inventory, opt.local), indent=2))
