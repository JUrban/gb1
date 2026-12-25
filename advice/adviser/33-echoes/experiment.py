"""Score lookups against the 1929/30 development archive after ranking."""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from echoes import grams, selection, text_scores, visual

KITS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(KITS / "13-choices"), str(KITS / "32-avoidance")]
from compare import ROOT, folds_data, score
from search import load


def keep(key):
    return key[0] not in {32, 33, 58, 59} and key != (22, 20)


def inputs(path):
    d = json.loads((ROOT / "config/folds.json").read_text())
    folds = {p: r["fold"] for r in d["folds"] for p in r["pages"]}
    if set(folds) & set(d["test_pages_excluded"]):
        raise ValueError("reserved pages")
    with np.load(path) as a:
        keys = a["keys"].tolist()
        words = a["names"].tolist()
    named = defaultdict(dict)
    for (p, r, w), name in zip(keys, words, strict=True):
        if p not in folds or w in named[p, r]:
            raise ValueError("invalid gallery")
        if keep((p, r)):
            named[p, r][w] = name
    # The validation above may instantiate excluded rows. Drop all empty entries.
    named = {k: v for k, v in sorted(named.items()) if v}
    if not named:
        raise ValueError("empty gallery")
    queries = {}
    total = 0
    for fold, rows in folds_data():
        for r, l, _ in rows:
            total += 1
            q = tuple(r["key"])
            if folds[q[0]] != fold or q in queries:
                raise ValueError("bad archive key")
            if keep(q):
                first = score.words(r["first"])
                pool = set(first).union(
                    *(
                        score.words(s)
                        for s in [r["strict"], r["best"], l["strict"], l["best"]]
                    )
                )
                queries[q] = first, pool, score.words(r["ref"])
    if total != 540:
        raise ValueError("changed archive")
    return folds, named, queries


def candidates(queries, examples, folds, editorial):
    return np.array(
        [
            [p != s and (editorial or folds[p] != folds[s]) for s, _ in examples]
            for p, _ in queries
        ]
    )


def prepare(named):
    index = defaultdict(set)
    for j, line in enumerate(named.values()):
        for n in (1, 2, 3):
            for gram in grams(line, n):
                index[gram].add(j)
    return index


def evaluate(queries, index, choices):
    """Positions are relative to the normalized reference. Count each only once."""
    out = defaultdict(set)
    for i, ((first, pool, reference), chosen) in enumerate(
        zip(queries.values(), choices, strict=True)
    ):
        selected = set(chosen)
        for n in (1, 2, 3):
            for j in range(len(reference) - n + 1):
                gram = tuple(reference[j : j + n])
                if n > 1 and max(map(len, gram)) < 5:
                    continue
                if not (index.get(gram, set()) & selected):
                    continue
                for pos in range(j, j + n):
                    out[n, "all"].add((i, pos))
                    if reference[pos] not in first:
                        out[n, "first"].add((i, pos))
                    if reference[pos] not in pool:
                        out[n, "five"].add((i, pos))
    return out


def count(s):
    return {"rows": len({i for i, j in s}), "positions": len(s)}


def summarize(hits):
    return {
        tag: {kind: count(hits[n, kind]) for kind in ("all", "first", "five")}
        for tag, n in [("words", 1), ("pairs", 2), ("triples", 3)]
    } | {
        "without_pair": {
            kind: count(hits[1, kind] - hits[2, kind])
            for kind in ("all", "first", "five")
        }
    }


def rows(s):
    return {i for i, j in s}


def result(queries, examples, choices):
    idx = prepare(examples)
    scored = {k: evaluate(queries, idx, v) for k, v in choices.items()}
    a = scored["component_2"]
    others = {}
    for key in [
        "component_1",
        "component_2_reversed",
        "component_2_rotated",
        "token_2",
        "text",
    ]:
        b = scored[key]
        others[key] = {}
        for kind in ("all", "first", "five"):
            ua, ub = a[2, kind], b[2, kind]
            others[key][kind] = {
                "rows_won": len(rows(ua) - rows(ub)),
                "rows_lost": len(rows(ub) - rows(ua)),
                "new_positions": count(ua - ub),
            }
    detail = []
    qkeys = list(queries)
    for i, p in sorted(scored["available"][2, "first"]):
        hit = [
            k for k, s in scored.items() if k != "available" and (i, p) in s[2, "first"]
        ]
        detail.append(
            {
                "query": list(qkeys[i]),
                "position": p,
                "missing_in_five": (i, p) in scored["available"][2, "five"],
                "found_by": hit,
            }
        )
    return {
        "metrics": {name: summarize(s) for name, s in scored.items()},
        "pairs_vs": others,
        "misses_with_pair_available": detail,
    }


def run(gallery, inventory, local=None):
    folds, named, queries = inputs(gallery)
    q, g = list(queries), list(named)
    if g != sorted(g):
        raise ValueError("gallery order")
    versions = {"other_folds": False, "other_pages": True}
    allowed = {tag: candidates(q, g, folds, edit) for tag, edit in versions.items()}
    choices = {}
    for tag, valid in allowed.items():
        scores = text_scores(
            [v[0] for v in queries.values()], list(named.values()), valid
        )
        choices[tag] = {
            "available": [np.flatnonzero(r).tolist() for r in valid],
            "text": selection(scores, valid),
        }
    keys, vectors = load(inventory)
    for key, scores, perm in visual(keys, vectors, q, g, folds):
        for tag, valid in allowed.items():
            # Exclude the source of a rotated photo as well as the actual query.
            ok = valid if perm is None else valid & valid[perm]
            choices[tag][key] = selection(scores, ok)
    if local is not None:
        if local.resolve().is_relative_to(ROOT):
            raise ValueError("private output only")
        local.write_text(
            json.dumps(
                {
                    tag: {k: v for k, v in methods.items() if k != "available"}
                    for tag, methods in choices.items()
                }
            )
        )
    info = {
        "queries": len(q),
        "pages": len({p for p, r in q}),
        "gallery": len(g),
        "gallery_pages": len({p for p, r in g}),
        "words": sum(len(ref) for f, pool, ref in queries.values()),
        "absent_first": sum(
            w not in f for f, pool, ref in queries.values() for w in ref
        ),
        "absent_five": sum(
            w not in pool for f, pool, ref in queries.values() for w in ref
        ),
    }
    return {"sample": info} | {
        tag: result(queries, named, methods) for tag, methods in choices.items()
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("gallery", type=Path)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--local", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.gallery, args.inventory, args.local), indent=2))
