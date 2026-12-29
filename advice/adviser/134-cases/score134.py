"""Recompute the visual scores from original photos. Only evaluation reads gap text."""

import itertools
import json
import re
import sys
from pathlib import Path

import numpy as np

from cases134 import consequences, masked, options, read, row_choices, survivors

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "133-joint"))

from joint133 import terms
from reader133 import SCALE, ink132, inputs, logic132, strokes, train_predict


def locations():
    table = {}
    for line in (HERE / "centres.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        k, x, y, form = line.split()
        if k in table or not re.fullmatch(r"[v+][AB]M", form):
            raise ValueError(line)
        table[k] = (int(k.split(".")[0]), int(x), int(y), form)
    expected = (
        ["vAM"] * 4
        + ["+AM"] * 4
        + ["vAM"] * 2
        + ["+AM"] * 2
        + ["vBM"] * 2
        + ["+BM"] * 2
    )
    expected += ["vAM", "vBM", "vAM", "+BM", "vAM", "+BM"]
    if [v[3] for v in table.values()][:22] != expected:
        raise ValueError("wrong list order")
    return table


def measurements(table):
    coords, labels, _ = logic132.read()
    train = {k: c for k, c in coords.items() if c[0] in (50, 51)}
    slots, x, photos, _ = inputs(train, {k: labels[k].upper() for k in train})
    y = np.array([int(terms(labels[k])[s].islower()) for k, s in slots])
    records = {
        r["page"]: r
        for r in json.loads(
            (ink132.ROOT / "annotations/pages_manifest.json").read_text()
        )
        if r["page"] in (47, 48)
    }
    targets = {r["photo"] for r in records.values()}
    if (
        targets.intersection(photos)
        or len(targets) != 2
        or len(set(photos)) != 1
        or len(y) != 58
    ):
        raise ValueError("photo split changed")
    images = {p: ink132.mask(rec) for p, rec in records.items()}
    indices, features = [], []
    for i, (k, (p, cx, cy, form)) in enumerate(list(table.items())[:22]):
        offsets = (-43, 44) if form[0] == "v" else (-27, 41)
        for side, dx in enumerate(offsets):
            if k == "47.13d" and side == 1:
                continue
            indices.append(2 * i + side)
            features.append([side, *strokes(images[p], cx + dx, cy)])
    scores = np.zeros(44, dtype=np.int64)
    scores[indices] = np.rint(train_predict(x, y, np.array(features)) * SCALE).astype(
        np.int64
    )
    peak = np.zeros_like(scores)
    peak[indices] = np.rint(np.max(np.array(features)[:, 1:], axis=1) * SCALE).astype(
        np.int64
    )
    return scores, peak


def visual(table):
    return measurements(table)[0]


def source_row(k):
    # The gap record for 19 contains both lines of the first column.
    # Record 20 contains both lines of the two other columns.
    if k.startswith(("47.19", "47.20")):
        return "19" if k.endswith("a") else "20"
    return k.split(".")[1][:2]


def reference(table):
    """Use bar annotations on these rows only. Ignore prose and canceled material."""
    rows = {
        p: json.loads((ink132.ROOT / f"annotations/gaps2930/p{p:03}.json").read_text())[
            "rows"
        ]
        for p in (47, 48)
    }
    tokens = {}
    for k, (p, _, _, f) in table.items():
        row = source_row(k)
        if (p, row) not in tokens:
            text = " ".join(
                s
                for s in rows[p][row]["text"].split("$")[1::2]
                if "M" in s and ("A" in s or "B" in s)
            )
            tokens[p, row] = re.findall(r"\\overline\{([ABM])\}|([ABM])", text)
    key = []
    for k, (p, _, _, f) in table.items():
        pool = tokens[p, source_row(k)]
        for letter in f[1:]:
            bar, plain = pool.pop(0)
            if (bar or plain) != letter:
                raise ValueError(k)
            key.append(int(bool(bar)))
    if any(tokens.values()):
        raise ValueError("unexpected formula")
    return np.array(key)


def stats(pred, ref):
    ok = pred == ref
    boundaries = [0, 8, 16, 24, 32, 36, 40, 44]
    return (
        int(ok.sum()),
        int(ok.reshape(-1, 2).all(1).sum()),
        sum(int(ok[a:b].all()) for a, b in itertools.pairwise(boundaries)),
        int(ok[:16].sum()),
        int(ok[16:32].sum()),
        int(ok[32:].sum()),
    )


def hidden(pred, ref):
    return tuple(
        int(v.sum()) for v in (pred == ref, (pred >= 0) & (pred != ref), pred < 0)
    )


def rejected(table, ref):
    entries = [
        (f[0], int(ref[2 * i]), int(ref[2 * i + 1]))
        for i, (_, _, _, f) in enumerate(table.values())
        if i >= 22
    ]
    return [
        bool(consequences(tuple(entries[i : i + 2]))) for i in range(0, len(entries), 2)
    ]


def main():
    table = locations()
    scores = visual(table)
    stages = options()
    predictions = {k: read(v, scores) for k, v in stages.items()}
    key = reference(table)
    ref = key[:44]
    print("47.19–23 informative?", rejected(table, key))
    print(
        "good counts",
        sorted({len(survivors(a, b)) for a in row_choices() for b in row_choices()}),
    )
    for label, values in (("real", scores), ("exchange", scores.copy())):
        if label == "exchange":
            values[[38, 39, 42, 43]] = values[[42, 43, 38, 39]]
        print(
            label,
            "terms, expressions, groups, early, rows, display | maximizers | hidden right/wrong/tied",
        )
        print("ink", stats(values > 0, ref))
        for k, v in stages.items():
            pred, ties = read(v, values)
            print(
                k, len(v), stats(pred, ref), ties, hidden(masked(v, values), ref[32:])
            )
    print(
        "site log odds, reference, independent, local, product, swap, masked local/product/swap"
    )
    probes = [masked(stages[k], scores) for k in ("local", "product", "swap")]
    for i, (s, r) in enumerate(zip(scores, ref, strict=True)):
        print(
            list(table)[i // 2],
            i % 2,
            round(int(s) / SCALE, 3),
            r,
            int(s > 0),
            *(predictions[k][0][i] for k in ("local", "product", "swap")),
            *([v[i - 32] for v in probes] if i >= 32 else []),
        )


if __name__ == "__main__":
    main()
