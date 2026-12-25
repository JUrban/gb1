"""Does the additional bend in Fragen help decide other -e versus -en pairs?"""

import argparse
import csv
import itertools
import json
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from compare_ink import tag
from wider import ROOT, main_parts, prepare


def edge(mask, scale):
    """Seven bins left-to-right, in the last 0.7 local scales of the largest component."""
    a = main_parts(mask, 1)
    h, w = a.shape
    if w < 0.7 * scale:
        return None
    y = (h - np.argmax(a[::-1], axis=0)) / scale
    x = [round(w - scale * i / 10) for i in range(7, -1, -1)]
    if not all(b > a for a, b in itertools.pairwise(x)):
        return None
    return np.array([np.median(y[a:b]) for a, b in itertools.pairwise(x)])


def page(job):
    return [(key, edge(mask, s)) for key, mask, s in prepare(job, allow_empty=True)]


def collect(jobs):
    reserved = set(
        json.loads((ROOT / "config/folds.json").read_text())["test_pages_excluded"]
    )
    pin = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    manifest = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    labels = {}
    boxes = {}
    with (ROOT / "transcription/occurrences.tsv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            key = tuple(int(r[c]) for c in ("page", "line", "word"))
            if key[0] in reserved or r["alignment"] != "hand" or not r["norm"]:
                continue
            labels[key] = r["norm"]
            boxes[key] = r["bbox"]
    counts = Counter(labels.values())
    pairs = sorted(
        w
        for w, n in counts.items()
        if w.endswith("e")
        and w != "frage"
        and counts[w + "n"]
        and (min(n, counts[w + "n"]) >= 2 or w.endswith("ge"))
    )
    focus = {n for w in pairs for n in (w, w + "n")}
    per = defaultdict(list)
    for k, w in labels.items():
        if w in focus or w in ("frage", "fragen") or k == (22, 16, 0):
            per[k[0]].append((k, boxes[k]))
    tasks = [
        (r, pin[f"{r['page']:03d}"]["rows"], per[r["page"]])
        for r in manifest
        if r["page"] in per
    ]
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        profiles = {k: z for batch in pool.map(page, tasks) for k, z in batch}
    if set(per) != {j[0]["page"] for j in tasks}:
        raise ValueError("missing page")
    d = defaultdict(list)
    for k, z in profiles.items():
        if z is not None:
            d[labels[k]].append(z)
    return labels, pairs, counts, profiles, d


def flat(v):
    return [round(float(x), 4) for x in v]


def center(v):
    return v - v.mean()


def auc(short, long):
    v = np.subtract.outer(long, short)
    return float((np.sum(v > 0) + 0.5 * np.sum(v == 0)) / v.size)


def evaluate(jobs):
    labels, pairs, counts, profiles, d = collect(jobs)
    cases = {}
    if (len(d["frage"]), len(d["fragen"])) != (10, 1):
        raise ValueError("different template list")
    a = center(np.mean(d["frage"], axis=0))
    b = center(np.mean([*d["fragen"], profiles[(22, 16, 0)]], axis=0))

    def predict(v):
        u = center(v)
        return (
            v[3:5].mean() - v[:2].mean(),
            np.sum((u - a) ** 2) - np.sum((u - b) ** 2),
        )

    for k, z in profiles.items():
        if labels[k] in ("frage", "fragen") or k == (22, 16, 0):
            cases[tag(k)] = [labels[k], flat(z), flat(predict(z))]

    all_pairs = {}
    metrics = {}
    for cohort in ("at_least_two", "ge"):
        slots = []
        rows = used = eligible = retained = 0
        for w in pairs:
            t = w + "n"
            if (cohort == "ge" and not w.endswith("ge")) or (
                cohort != "ge" and min(counts[w], counts[t]) < 2
            ):
                continue
            eligible += 1
            rows += counts[w] + counts[t]
            used += len(d[w]) + len(d[t])
            record = {
                "n": [counts[w], counts[t]],
                "usable": [len(d[w]), len(d[t])],
                "auc": None,
            }
            all_pairs[w] = record
            if not d[w] or not d[t]:
                continue
            v = [
                auc(x, y)
                for x, y in zip(
                    np.array([predict(z) for z in d[w]]).T,
                    np.array([predict(z) for z in d[t]]).T,
                    strict=True,
                )
            ]
            record["auc"] = flat(v)
            slots.append(v)
            retained += len(d[w]) + len(d[t])
        a01 = np.asarray(slots)
        metrics[cohort] = {
            "pairs": eligible,
            "comparable": len(slots),
            "cuts": rows,
            "usable": used,
            "in_comparisons": retained,
            "mean_auc": flat(a01.mean(axis=0)),
            "wins": (a01 > 0.5).sum(axis=0).tolist(),
            "ties": (a01 == 0.5).sum(axis=0).tolist(),
        }
    return {"metrics": metrics, "examples": cases, "pairs": all_pairs}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=1)
    print(
        json.dumps(
            evaluate(ap.parse_args().jobs), ensure_ascii=False, indent=2, sort_keys=True
        )
    )
