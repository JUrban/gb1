"""Test the reading in the indexed interval 92.17.4 against other pages."""

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "49-agreement")]
from diagonal49 import offset, select
from search49 import keep, metadata, units

from cues79 import RESERVED, ROOT

TARGET = (92, 17, 4)
PAIR = ("nur", "können")


def index(census):
    pool = set(metadata()) - {92}
    doubts = {
        (r["page"], r["line"], r["k"])
        for r in json.loads((ROOT / "config/label_doubts.json").read_text())["words"]
    }
    boxes = defaultdict(dict)
    with np.load(census) as ar:
        keys = ar["keys"].tolist()
        if len(keys) != 50148 or {p for p, *_ in keys} != set(range(1, 126)) - RESERVED:
            raise ValueError("changed inventory")
        for j, (p, r, t, _, *b) in enumerate(keys):
            if t == 1:
                boxes[p, r][j] = b
        found = defaultdict(list)
        eligible = Counter()
        with (ROOT / "transcription/occurrences.tsv").open() as f:
            for w in csv.DictReader(f, delimiter="\t"):
                key = p, r, _ = tuple(
                    int(w[field]) for field in ("page", "line", "word")
                )
                if key != TARGET and (
                    p not in pool or key in doubts or not keep((p, r))
                ):
                    continue
                if w["alignment"] != "hand" or not w["norm"]:
                    continue
                label = "?" if key == TARGET else w["norm"]
                eligible[label] += 1
                x, _, u, _ = map(int, w["bbox"].split(","))
                j = select(boxes[p, r], x, u)
                if j is not None:
                    found[j].append((key, label))
        records = []
        for j, choices in sorted(found.items()):
            if len(choices) != 1:
                continue
            key, label = choices[0]
            pg, r, _ = key
            x, y, u, v = boxes[pg, r][j]
            records.append((key, label, offset(boxes[pg, r], j), (u - x) / (v - y), j))
        desc = units(ar["x"][[r[-1] for r in records]].astype(float))
    if [k for k, label, *_ in records if label == "?"] != [TARGET]:
        raise ValueError("no unique target")
    return eligible, records, desc


def extended(x, words, p, here, local, classes):
    """Post hoc. A candidate must be within half a local median height."""
    indices = np.flatnonzero(np.isin(words, [*classes, "?"]))
    results = {}
    for gated in (False, True):
        counts = {label: Counter() for label in (*classes, "?")}
        for i in indices:
            train = [j for j in indices if p[j] != p[i] and j != here]
            if gated:
                train = [
                    j
                    for j in train
                    if local[i] is not None
                    and local[j] is not None
                    and abs(local[j] - local[i]) <= 0.5
                ]
            label = words[train[np.argmax(x[train] @ x[i])]] if train else "skip"
            counts[words[i]][str(label)] += 1
        results["height_gate" if gated else "shape"] = counts
    return results


def score(census):
    eligible, records, x = index(census)
    keys, words, local, aspect, ids = zip(*records, strict=True)
    p = np.array([k[0] for k in keys])
    w = np.array(words)
    here = words.index("?")
    if np.any((p == 92) & (w != "?")):
        raise ValueError("same-page comparison")
    totals = {}
    for method, feature in (("shape", None), ("local", local), ("aspect", aspect)):
        correct = Counter()
        counts = Counter()
        for i in np.flatnonzero(np.isin(w, [*PAIR, "?"])):
            if feature is None:
                train = np.flatnonzero((p != p[i]) & np.isin(w, PAIR))
                win = w[train[np.argmax(x[train] @ x[i])]]
            else:
                if feature[i] is None:
                    continue
                d = np.array(feature, dtype=float)
                means = [np.nanmean(d[(w == label) & (p != p[i])]) for label in PAIR]
                win = PAIR[np.argmin(abs(means - d[i]))]
            if i == here:
                totals[method] = {"target": str(win)}
            else:
                counts[w[i]] += 1
                correct[w[i]] += int(w[i] == win)
        totals[method]["validation"] = {
            label: [correct[label], counts[label]] for label in PAIR
        }
    sim = x @ x[here]
    order = np.argsort(-sim, kind="stable")
    neighbours = []
    nearest = {}
    for i in order:
        if i == here:
            continue
        match = dict(
            word=words[i],
            address=keys[i],
            cosine=round(float(sim[i]), 4),
            offset=round(local[i], 4) if local[i] is not None else None,
        )
        if len(neighbours) < 8:
            neighbours.append(match)
        if words[i] in (*PAIR, "müssen", "nun") and words[i] not in nearest:
            nearest[words[i]] = match
    for label in list(nearest):
        nearest[label] = dict(
            nearest[label],
            eligible=eligible[label],
            used=words.count(label),
            mean_local=round(
                float(np.nanmean(np.array(local, dtype=float)[w == label])), 4
            ),
        )
    return dict(
        extended=extended(x, w, p, here, local, (*PAIR, "müssen", "nun")),
        target=TARGET,
        component=int(ids[here]),
        offset=round(local[here], 4),
        methods=totals,
        candidates=nearest,
        all_neighbours=neighbours,
        n_other=len(records) - 1,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("census", type=Path)
    print(
        json.dumps(
            score(parser.parse_args().census),
            sort_keys=True,
            indent=2,
            ensure_ascii=False,
        )
    )
