"""Cross-check cv_tune --out against the stored blind readings, then compare fixed arms by chunk."""

import argparse
import json
from pathlib import Path

import numpy as np


def dist(a, b):
    # Levenshtein edits on characters or tokens
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        curr = [i]
        for j, y in enumerate(b, 1):
            curr.append(min(prev[j] + 1, curr[-1] + 1, prev[j - 1] + int(x != y)))
        prev = curr
    return prev[-1]


def verify(repo, readings, tune, folds):
    cfg = json.loads((repo / "config/folds.json").read_text())
    block = {p: i for i, chunk in enumerate(cfg["chunks"]) for p in chunk}
    base = {}
    data = json.loads(tune.read_text())
    if data["sets"].get("config") != {} or set(data["sets"]) != set(data["lines"]):
        raise ValueError("config or arm list mismatch")
    if len(set(folds)) != len(folds) or not folds:
        raise ValueError("duplicate or empty folds")
    problems = []
    for k in folds:
        f = next(f for f in cfg["folds"] if f["fold"] == k)
        if set(f["pages"]) & set(cfg["test_pages_excluded"]):
            raise ValueError("test overlap")
        ref = {}
        for p in f["pages"]:
            obj = json.loads((readings / f"p{p:03d}.json").read_text())
            if (
                obj["page"] != f"p{p:03d}"
                or not obj["blind"]
                or not set(f["pages"] + cfg["test_pages_excluded"])
                <= set(obj["heldout"])
            ):
                raise ValueError(f"unverified blind fold, page {p}")
            for r in obj["lines"]:
                if not r.get("text") or r.get("approx"):
                    continue
                key = (p, r["line"])
                if key in ref:
                    raise ValueError(f"duplicate {key}")
                ref[key] = (r["text"], r["lm_text"])
        if (len(ref), sum(len(t.split()) for t, h in ref.values())) != (
            f["scored_lines"],
            f["scored_tokens"],
        ):
            raise ValueError(f"coverage failure in blind fold {k}")
        base[k] = {}
        for name, fold_rows in data["lines"].items():
            rows = fold_rows[str(k)]
            arm = {(r["page"], r["line"]): r for r in rows}
            if len(rows) != len(arm) or arm.keys() != ref.keys():
                raise ValueError(f"line set mismatch {k} {name}")
            for key, (t, h) in ref.items():
                r = arm[key]
                check = {
                    "n": len(t.split()),
                    "nc": len(t),
                    "err": dist(r["hyp"].split(), t.split()),
                    "cerr": dist(r["hyp"], t),
                }
                if "ref" in r:
                    check["ref"] = t
                if name == "config":
                    check["hyp"] = h
                bad = [field for field, val in check.items() if val != r[field]]
                if bad:
                    problems.append(
                        {
                            "fold": k,
                            "setting": name,
                            "page": key[0],
                            "line": key[1],
                            "fields": bad,
                        }
                    )
            base[k][name] = arm
    if problems:
        print(
            json.dumps(
                {"mismatches": len(problems), "first_30": problems[:30]}, indent=2
            )
        )
        raise ValueError("resolve mismatches before comparing")
    print(
        "Matched stored first choices and edit counts on",
        sum(len(v["config"]) for v in base.values()),
        "lines.",
    )
    reports = {}
    for name in data["sets"]:
        stats = {}
        for k, arms in base.items():
            for key, r in arms[name].items():
                row = stats.setdefault(block[key[0]], np.zeros(4, dtype=np.int64))
                row += np.array(
                    [r["err"], r["n"], arms["config"][key]["err"], r["orc"]]
                )
        totals = np.array(list(stats.values()))
        e, n, b, o = map(int, totals.sum(0))
        rng = np.random.default_rng(42)
        sample = totals[rng.integers(len(stats), size=(10000, len(stats)))].sum(1)
        ci = np.percentile(
            100 * (sample[:, 0] - sample[:, 2]) / sample[:, 1], [2.5, 97.5]
        )
        reports[name] = {
            "errors": e,
            "tokens": n,
            "oracle20": o,
            "delta_by_fold": {
                k: sum(r["err"] - a["config"][key]["err"] for key, r in a[name].items())
                for k, a in base.items()
            },
            "delta_pp": round(100 * (e - b) / n, 3),
            "chunks": len(stats),
            "paired_chunk_interval_pp": ci.round(3).tolist(),
        }
    print(json.dumps(reports, indent=2))
    return reports


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("repo", type=Path)
    ap.add_argument("readings", type=Path)
    ap.add_argument("tune", type=Path)
    ap.add_argument("--folds", default="0,1,2,3,4")
    a = ap.parse_args()
    verify(a.repo, a.readings, a.tune, list(map(int, a.folds.split(","))))
