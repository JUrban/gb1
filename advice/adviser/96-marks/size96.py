"""Test physical size as a location cue before comparing word shapes."""

import argparse
import json
from pathlib import Path

import numpy as np

import score96 as s


def typical(pool, meta):
    sizes = [meta[k]["components"][0][2:] for keys in pool.values() for k in keys]
    return np.median(sizes, axis=0)


def choose(boxes, center, agreed):
    sizes = np.asarray(boxes)[:, 2:]
    distance = np.abs(np.log(sizes / center)).sum(axis=1).round(12)
    fixed = int(distance.argmin())
    vetoed = agreed if distance[agreed] < distance[0] else 0
    return fixed, vetoed


def apply(rows, meta, features):
    first = s.training(meta)
    cache = {}
    results = []
    for r in rows:
        key, g = r["key"], r["guesses"]
        photo = meta[key]["photo"]
        if photo not in cache:
            pool = s.bank(first, photo)
            cache[photo] = list(pool), s.matrices(pool, features), typical(pool, meta)
        names, (a, b), center = cache[photo]
        fixed, guarded = choose(meta[key]["components"], center, g["agreed"][0])
        query = np.array([features[f"{key}-{i}"] for i in range(r["n"])])
        x, y = query @ a.T, query @ b.T
        pick = int(((x[fixed] + y[fixed]) / 2).round(12).argmax())
        truth = names.index(r["word"])
        guesses = dict(
            largest=g["largest"],
            fixed=(fixed, names[pick]),
            guarded=g["agreed"] if guarded else g["largest"],
        )
        results.append(
            dict(
                key=key,
                page=r["page"],
                marked=r["marked"],
                word=r["word"],
                guesses=guesses,
                ab=s.challenge(x, y, a, truth, fixed),
                ba=s.challenge(y, x, b, truth, fixed),
            )
        )
    return results


def report(rows):
    return dict(
        n=len(rows),
        fixed=s.blind_change(rows, "fixed"),
        guarded=s.blind_change(rows, "guarded"),
        prompted={
            ab: {
                label: s.prompted_change(rows, ab, label) for label in ["true", "foil"]
            }
            for ab in ("ab", "ba")
        },
    )


def analyze(folder):
    meta, features = s.load(folder)
    rows, demo, _ = s.trials(meta, features)
    sized = apply(rows, meta, features)
    return dict(
        all=report(sized),
        marked=report([r for r in sized if r["marked"]]),
        bare=report([r for r in sized if not r["marked"]]),
        demo=apply(demo, meta, features),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    print(json.dumps(analyze(ap.parse_args().folder), sort_keys=True, indent=2))
