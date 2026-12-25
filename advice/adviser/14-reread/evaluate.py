"""Offline cross-fitted check of recommendations to request a fresh reading."""

import argparse
import json
import random
import sys
import tarfile
from dataclasses import dataclass
from pathlib import Path

from router import add_geometry, predict, text_features
from sklearn.linear_model import PoissonRegressor
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "13-choices"))
from choices import distance
from compare import ROOT, folds_data, score


@dataclass
class Record:
    fold: int
    key: tuple
    text: list
    geom: list
    missing: int
    n: int
    errors: int


def metadata(archive, prefix, field):
    result = {}
    with tarfile.open(ROOT / f"reports/correct_a1_lmb_{archive}_v1.tar.gz") as arc:
        for f in arc:
            if not f.name.startswith(prefix + "/f") or not f.name.endswith(".json"):
                continue
            r = json.load(arc.extractfile(f))
            for k, v in r["rows"].items():
                key = int(r["page"]), int(k)
                if key in result:
                    raise ValueError("ambiguous metadata")
                result[key] = v.get(field, [])
    return result


def records(geometry):
    changes = metadata("text", "a1_lmb/text_v1_opus", "changes")
    checks = metadata("look", "look_v1_opus", "checks")
    for fold, rows in folds_data():
        for t, l, _ in rows:
            key = tuple(t["key"])
            p, i = key
            strings = [t["first"], t["strict"], t["best"], l["strict"], l["best"]]
            text = text_features(
                strings,
                score.words,
                distance,
                changes.get(key, []),
                checks.get(key, []),
            )
            geom = geometry[str(p)][i]
            ref = score.words(t["ref"])
            seen = set().union(*(score.words(s) for s in strings))
            yield Record(
                fold,
                key,
                text,
                geom,
                sum(w not in seen for w in ref),
                len(ref),
                distance(ref, score.words(l["strict"])),
            )


def fit(xs, y):
    norm = StandardScaler()
    z = norm.fit_transform(xs)
    model = PoissonRegressor(alpha=0.2, max_iter=500, tol=1e-8).fit(z, y)
    weights = model.coef_ / norm.scale_
    return {
        "bias": float(model.intercept_ - norm.mean_ @ weights),
        "weights": weights.tolist(),
    }


def crossfit(rows, x):
    result = {}
    for f in range(3):
        train = [r for r in rows if r.fold != f]
        m = fit([x[r.key] for r in train], [r.missing for r in train])
        for r in rows:
            if r.fold == f:
                result[r.key] = predict(m, x[r.key])
    return result


def report(rows, ranks, share):
    out = {}
    for name, pred in ranks.items():
        by_fold = []
        chosen = []
        for f in range(3):
            group = sorted(
                (r for r in rows if r.fold == f), key=lambda r: (-pred[r.key], r.key)
            )
            take = group[: round(len(group) * share)]
            chosen.extend(take)
            by_fold.append(sum(r.missing for r in take))
        out[name] = {
            "n": len(chosen),
            "caught": sum(by_fold),
            "folds": by_fold,
            "errors": sum(r.errors for r in chosen),
            "rows_with_misses": sum(r.missing > 0 for r in chosen),
            "word_positions": sum(r.n for r in chosen),
        }
    out["uniform_expected"] = sum(
        sum(r.missing for r in group) * round(len(group) * share) / len(group)
        for group in ([r for r in rows if r.fold == f] for f in range(3))
    )
    return out


def rankings(rows):
    x = {r.key: r.text for r in rows}
    full = {r.key: add_geometry(r.text, r.geom) for r in rows}
    shuffled = {}
    rng = random.Random(1927)
    for f in range(3):
        group = [r for r in rows if r.fold == f]
        measurements = [r.geom for r in group]
        rng.shuffle(measurements)
        for r, m in zip(group, measurements, strict=True):
            shuffled[r.key] = add_geometry(r.text, m)
    return {
        "text": crossfit(rows, x),
        "ink": crossfit(rows, full),
        "permuted": crossfit(rows, shuffled),
        "length": {r.key: r.text[0] for r in rows},
        "disagreement": {r.key: r.text[12] for r in rows},
        "oracle": {r.key: r.missing for r in rows},
    }


def summary(rows, ranks):
    return {
        "n": len(rows),
        "absent": sum(r.missing for r in rows),
        "errors": sum(r.errors for r in rows),
        "affected": sum(r.missing > 0 for r in rows),
        "by_budget": {f"{p}%": report(rows, ranks, p / 100) for p in (10, 20, 33, 50)},
    }


def run():
    ap = argparse.ArgumentParser()
    ap.add_argument("geometry", type=Path)
    opt = ap.parse_args()
    rows = list(records(json.loads(opt.geometry.read_text())))
    assert len({r.key for r in rows}) == len(rows) == 540
    assert (
        sum(r.missing for r in rows),
        sum(r.n for r in rows),
        sum(r.errors for r in rows),
    ) == (247, 2852, 318)
    ranks = rankings(rows)
    # Sensitivity check: use the same frozen rankings and adjust the eligible set only.
    regular = [r for r in rows if not r.text[6] and not r.text[7]]
    print(
        json.dumps(
            {"all": summary(rows, ranks), "regular": summary(regular, ranks)}, indent=2
        )
    )


if __name__ == "__main__":
    run()
