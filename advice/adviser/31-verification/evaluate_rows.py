"""Compare confidence on proposed words from archived 1929/30 development rows only."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

from verifier import Verifier, verify

KITS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(KITS / "28-families"), str(KITS / "29-uncut")]
from evaluate import ROOT, folds_data, read, score
from menus import groups, rotate


def along(ref, hyp):
    """For each hypothesis position, index of an aligned exact match, if any."""
    m, n = len(ref), len(hyp)
    cost = [list(range(n + 1))]
    for i, r in enumerate(ref, 1):
        row = [i]
        for j, h in enumerate(hyp, 1):
            row.append(min(cost[-1][j - 1] + (r != h), cost[-1][j] + 1, row[-1] + 1))
        cost.append(row)
    index = [None] * n
    while m or n:
        if m and n and cost[m][n] == cost[m - 1][n - 1] + (ref[m - 1] != hyp[n - 1]):
            if ref[m - 1] == hyp[n - 1]:
                index[n - 1] = m - 1
            m -= 1
            n -= 1
        elif m and cost[m][n] == cost[m - 1][n] + 1:
            m -= 1
        else:
            n -= 1
    return index


def rank(data, auto):
    k, w, x, g = data
    seen = set()
    pages = json.loads((ROOT / "config/folds.json").read_text())
    pages = {f["fold"]: set(f["pages"]) for f in pages["folds"]}
    out = []
    for f, rows in folds_data():
        addr = [tuple(t["key"]) for t, l, _ in rows]
        if seen.intersection(addr) or any(p not in pages[f] for p, i in addr):
            raise ValueError("misregistered rows")
        seen.update(addr)
        train = g != f
        if set(k[train, 0]).intersection(pages[f]):
            raise ValueError("query page in training data")
        ids = groups(addr, auto[0])
        if not all(ids):
            raise ValueError("empty image row")
        for seq in ids:
            if list(auto[0][seq, 2]) != sorted(set(auto[0][seq, 2])):
                raise ValueError("order or duplicate")
        swap = rotate(addr, list(map(len, ids)))
        ix = [i for idx in ids for i in idx]
        v = Verifier(x[train], w[train])
        prediction = v.predict(auto[1][ix])
        local = groups(addr, auto[0][ix])
        for j, (t, l, _) in enumerate(rows):
            for stage, ans in [("text", t["best"]), ("look", l["best"])]:
                words = score.words(ans)
                matches = verify(v, prediction, local[j], words)
                rotated = verify(v, prediction, local[swap[j]], words)
                kept = along(score.words(t["first"]), words)
                actual = along(score.words(t["ref"]), words)
                for pos, (word, a, b, i, m) in enumerate(
                    zip(words, matches, rotated, kept, actual, strict=True)
                ):
                    out.append(
                        dict(
                            fold=f,
                            key=[*addr[j], pos],
                            stage=stage,
                            word=word,
                            changed=i is None,
                            correct=m is not None,
                            **a,
                            rotated=b["letter"],
                            exact_rotated=b["exact"],
                        )
                    )
        del v, prediction
    if seen != set(map(tuple, auto[0][:, :2])):
        raise ValueError("unexpected image addresses")
    return out


def auc(truth, values):
    y = np.array(truth, bool)
    right = int(y.sum())
    wrong = len(y) - right
    if not right or not wrong:
        return None
    r = rankdata(values)
    return round(float((r[y].sum() - right * (right + 1) / 2) / (right * wrong)), 4)


def stats(rows):
    truth = [r["correct"] for r in rows]
    low = sorted(rows, key=lambda r: (r["letter"], r["key"]))[: len(rows) // 4]
    return {
        "n": len(rows),
        "errors": truth.count(False),
        "alerts": len(low),
        "caught": sum(not r["correct"] for r in low),
        "auc": {
            k: auc(truth, [r[k] for r in rows])
            for k in [
                "letter",
                "rotated",
                "wide",
                "exact",
                "exact_rotated",
                "exact_wide",
                "frequency",
            ]
        },
    }


def report(records):
    out = {}
    for stage in ["text", "look"]:
        data = [r for r in records if r["stage"] == stage]
        changed = [r for r in data if r["changed"]]
        out[stage] = {
            "all": stats(data),
            "kept": stats([r for r in data if not r["changed"]]),
            "changed": stats(changed),
            "long": stats([r for r in changed if len(r["word"]) >= 5]),
            "unseen": stats([r for r in changed if not r["frequency"]]),
            "known": stats([r for r in changed if r["frequency"]]),
            "fold": {
                str(f): stats([r for r in changed if r["fold"] == f]) for f in range(3)
            },
        }
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("search")
    p.add_argument("extra")
    p.add_argument("auto")
    p.add_argument("--local", type=Path)
    opt = p.parse_args()
    with np.load(opt.auto) as a:
        records = rank(read(opt.search, opt.extra), (a["keys"], a["x"]))
    if opt.local:
        if opt.local.resolve().is_relative_to(ROOT):
            raise ValueError("use a private directory outside the checkout")
        opt.local.write_text(json.dumps(records))
    print(json.dumps(report(records), indent=2))
