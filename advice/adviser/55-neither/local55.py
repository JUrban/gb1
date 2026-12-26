"""Search adjacent pages using only agreement words and unlabelled automatic cuts."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from dataclasses import asdict
from pathlib import Path

import numpy as np

from cases55 import HERE, ROOT, archive, digest, freeze, select, singles
from score55 import read_votes, score_panel, spread


def memory(rows):
    named = {}
    for key, r in rows.items():
        a, b = r["chain"], r["a1"]
        named[key] = {
            a[i]
            for i, j in singles(a, b).items()
            if a[i] == b[j] and a[i].isalpha() and len(a[i]) >= 3
        }
    return named


def nearby(key, rows, named):
    f, p, _ = key
    missing = set(rows[key]["chain"]) | set(rows[key]["a1"])
    donors = defaultdict(list)
    for k in sorted(named):
        if k != key and k[0] == f and abs(k[1] - p) <= 1:
            for w in named[k] - missing:
                donors[w].append(k)
    return {w: donors[w] for w in sorted(donors) if len(donors[w]) >= 2}


def inventory(path, rows):
    allowed = {(p, r) for _, p, r in rows}
    with np.load(path) as f:
        keys = f["keys"].tolist()
        if len(keys) != 50148 or {k[0] for k in keys} != set(range(1, 126)) - {
            25,
            45,
            64,
            85,
            91,
            113,
        }:
            raise ValueError("use the development census")
        ids = [j for j, k in enumerate(keys) if tuple(k[:2]) in allowed]
        x = f["x"][ids].astype(float)
    if not np.isfinite(x).all() or np.min(np.linalg.norm(x, axis=1)) <= 0:
        raise ValueError("invalid descriptors")
    x /= np.linalg.norm(x, axis=1)[:, None]
    units = defaultdict(list)
    positions = []
    for i, j in enumerate(ids):
        p, r, t, c, *box = keys[j]
        positions.append([p, r, t, c, *box])
        units[p, r, t].append(i)
    for group in units.values():
        group.sort(key=lambda i: (positions[i][4], positions[i][3]))
    return units, positions, x


def query(key, donors, t, units, x, only_first):
    probes = units.get((*key[1:], t), [])
    if only_first:
        probes = probes[:1]
    if not probes:
        return None
    hits = {}
    for donor in sorted({d for ds in donors.values() for d in ds}):
        ids = units.get((*donor[1:], t), [])
        if ids:
            scores = x[probes] @ x[ids].T
            hits[donor] = [
                (round(float(v[j]), 9), ids[j])
                for v, j in zip(scores, np.argmax(scores, axis=1), strict=True)
            ]
    best = None
    for i, q in enumerate(probes):
        for w, ds in donors.items():
            candidates = sorted(
                [hits[d][i] for d in ds if d in hits], key=lambda p: (-p[0], p[1])
            )
            if len(candidates) >= 2:
                k = (-candidates[1][0], i, w)
                if best is None or k < best[0]:
                    best = (k, {"word": w, "probe": q, "matches": candidates[:2]})
    return best[1] if best else None


def search(rows, questions, units, x):
    named = memory(rows)
    out = []
    for q in questions:
        donors = nearby(q.row, rows, named)
        result = {
            "frequency": min(donors, key=lambda w: (-len(donors[w]), w), default=None)
        }
        for t, tag in enumerate(("token", "component")):
            for first in (False, True):
                if first and (q.i, q.j) != (0, 0):
                    continue
                hit = query(q.row, donors, t, units, x, first)
                result[tag + ("_first" if first else "")] = hit
        out.append((asdict(q), donors, result))
    return out


def summarize(scores, frozen):
    by = defaultdict(Counter)
    audit = Counter()
    wins = defaultdict(list)
    first = Counter()
    for d, (key, donors, result) in zip(scores, frozen, strict=True):
        if asdict(d.pair) != key:
            raise ValueError("changed question")
        answer = d.triple[2] if d.triple else None
        g = d.kind
        audit[g] += 1
        by[g]["any_candidates"] += int(bool(donors))
        by[g]["possible"] += int(answer in donors)
        for name, value in result.items():
            if name.endswith("_first"):
                first[g] += int(name == "token_first")
            if value is None:
                continue
            word = value if name == "frequency" else value["word"]
            by[g][name + "_proposals"] += 1
            if answer == word:
                by[g][name + "_hit"] += 1
                wins[name].append(d.pair.row[1:])
    return {
        "n": dict(audit),
        "first": dict(first),
        "scores": dict(by),
        "hit_rows": dict(wins),
    }


def inspect(positions, rows, frozen):
    # The photographs are indexed only now. Record norm checks at the probe and donors.
    (example,) = [r for r in frozen if r[0]["row"][1:] == (42, 1) and r[0]["i"] == 0]
    permitted = {(p, r) for _, p, r in rows}
    bank = defaultdict(list)
    with (ROOT / "transcription/occurrences.tsv").open() as f:
        for w in csv.DictReader(f, delimiter="\t"):
            k = (int(w["page"]), int(w["line"]))
            if k in permitted and w["alignment"] == "hand":
                x, _, u, _ = map(int, w["bbox"].split(","))
                bank[k].append((x, u, w["norm"]))

    def check(index):
        p, r, t, c, x, y, u, v = positions[index]
        return {
            "key": [p, r, t, c],
            "box": [x, y, u, v],
            "inside": [w for a, b, w in bank[p, r] if 2 * a <= x + u < 2 * b],
        }

    return {
        "options": len(example[1]),
        "frequency": example[2]["frequency"],
        "retrieval": {
            k: {
                "word": t["word"],
                "probe": check(t["probe"]),
                "hits": [[s, check(j)] for s, j in t["matches"]],
            }
            for k, t in example[2].items()
            if k != "frequency" and t
        },
    }


def main(path):
    rows, _ = archive()
    if freeze(rows) != json.loads((HERE / "selected.json").read_text()):
        raise ValueError("changed inputs")
    cases = select(rows, "a1")[0]["dispute"]
    units, positions, x = inventory(path, rows)
    frozen = search(rows, cases, units, x)
    seal = digest(frozen)
    _, refs = archive(scoring=True)
    scores = score_panel(rows, refs, read_votes(), "a1")["dispute"]
    removed = {(37, 13), (37, 23), (43, 4), (43, 10), (26, 1)}
    rest = [
        t.triple for t in scores if t.kind == "third" and t.pair.row[1:] not in removed
    ]
    if len(rest) != 11:
        raise ValueError("sensitivity roster")
    return {
        "predictions": seal,
        "without_six": spread(rest),
        "retrieval": summarize(scores, frozen),
        "example": inspect(positions, rows, frozen),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("inventory", type=Path)
    print(json.dumps(main(parser.parse_args().inventory), indent=2, sort_keys=True))
