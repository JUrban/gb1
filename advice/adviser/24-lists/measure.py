"""Measure ranked groups, excluding the page used to collect examples."""

import json
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).resolve().parent


def tally(scores, pos, cutoff=0.64):
    if not set(pos) <= scores.keys():
        raise ValueError("unscored observation")
    ranked = sorted(scores, key=lambda x: (-scores[x], x))
    selected = [i for i in ranked if scores[i] >= cutoff]
    good = len(set(selected) & set(pos))
    n = tp = 0
    area = 0
    for _, tie in groupby(ranked, key=scores.get):
        group = list(tie)
        hit = len(set(group) & set(pos))
        n += len(group)
        tp += hit
        area += hit * tp / n
    return {
        "n": n,
        "positives": len(pos),
        "ap": round(area / len(pos), 4) if pos else None,
        "max": scores[ranked[0]] if n else None,
        "accepted": len(selected),
        "hits": good,
        "precision": round(good / len(selected), 4) if selected else None,
        "recall": round(good / len(pos), 4) if pos else None,
        "false_alarms": [i for i in selected if i not in pos],
    }


def compare(year):
    data = json.loads((HERE / f"results{year}.json").read_text())
    obs = json.loads((HERE / "observations.json").read_text())
    pages = {
        int(k): v
        for k, v in data.items()
        if k.isnumeric() and not (year == "27" and k == "4")
    }
    groups = {
        f"p{p:03d}_{i}": g for p, r in pages.items() for i, g in enumerate(r["gap"])
    }
    if len(groups) != obs["n" + year]:
        raise ValueError("panel count changed")
    return dict(
        pages=data["pages"] - (year == "27"),
        dot=sum(r["dot"] for r in pages.values()),
        gap_pages=sum(bool(r["gap"]) for r in pages.values()),
        **{
            rule: tally({k: g[rule] for k, g in groups.items()}, obs["pos" + year])
            for rule in ("ordered", "free")
        },
    )


if __name__ == "__main__":
    print(json.dumps({year: compare(year) for year in ("27", "29")}, indent=2))
