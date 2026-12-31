"""Test a second example per digit for training or for deciding when to pass."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from unittest.mock import patch

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "162-count"))
import trial162 as t

x, q, f = t.x, t.q, t.f
METHODS = ("definitions", "folios", "both", "screen")
SEEDS = range(162, 167)


def folio_bank(photos):
    boxes = {p: b for p, *b in t.records(HERE / "folios.tsv")}
    if list(boxes) != list(range(1, 10)):
        raise ValueError("expected folios 1 through 9")
    sources = {photos[p] for p in boxes}
    if len(sources) != 5 or sources.intersection(
        ph for p, ph in photos.items() if p not in boxes
    ):
        raise ValueError("check development photo split")
    bank = {}
    for rec in json.loads((x.f.ROOT / "annotations/pages_manifest.json").read_text()):
        p = rec["page"]
        if p not in boxes:
            continue
        if photos[p] != rec["photo"] or p in bank:
            raise ValueError("unexpected page or photo")
        mask = x.ink.ink_mask(x.ink.darkness(x.ink.from_original(rec)))
        a = x.tight(mask, boxes[p], t.CENTER)
        _, ids, stats, _ = cv2.connectedComponentsWithStats(a, connectivity=8)
        idx = 1 + stats[1:, cv2.CC_STAT_AREA].argmax()
        bank[p] = t.count.crop((ids == idx).astype(np.uint8) * 255)
    return [bank[p] for p in boxes]


def scenes(data):
    book = f.folios(*data[:2], False)
    scores = {}
    targets = {}
    for sh in x.r.SHIFTS:
        for keep in (False, True):
            _, page, masks = f.trial(*data, book, sh, False, keep)
            scores[sh, keep] = page["loop"]
            if keep:
                for a, b in zip(targets[sh], masks, strict=True):
                    np.testing.assert_array_equal(a, b)
            else:
                targets[sh] = masks
    return scores, targets


def classify(old, extra, feats, seed):
    """First nine feature rows are the new folios and are never scored as trials."""
    with patch.object(t.count, "SEED", seed):
        scores = np.column_stack(
            [
                t.count.fit(b).predict_proba(feats)[:, 1]
                for b in (old, extra, old + extra)
            ]
        )
    cutoff = max(0.5, scores[:9, 0].max())
    pred = 1 + (scores[9:] > 0.5).astype(int)
    screened = np.where(scores[9:, 0] > cutoff, 2, 0)
    return scores, np.column_stack([pred, screened])


def isolated(rows, answers):
    print("answers of two", *METHODS)
    for group in ("all", "matrix"):
        for size in (1, 2):
            idx = [
                i
                for i, (g, _, d, _) in enumerate(rows)
                if d == size and (group == "all" or group == g)
            ]
            print(group, size, len(idx), (answers[idx] == 2).sum(axis=0))


def alternatives(mat):
    """Keep the original row ID attached to each donor, even when sorted."""
    by_key = defaultdict(list)
    for ctrl in x.c.controls(np.arange(14)):
        for i, xs, ids in x.c.changed(ctrl):
            key = q.BASE.copy()
            key[x.r.SLICES[i]] = xs
            changed = mat[ids]
            result = t.decide(changed, key)
            source = None
            if result[0]:
                raw = sum(x.r.predict(changed[:, :11], "set"), ())
                j = np.flatnonzero((np.asarray(raw) >= 10) != q.DOUBLE)[0]
                source = int(ids[j])
            by_key[tuple(key)].append((source, result))
    if len(by_key) != 100:
        raise ValueError("incomplete alternatives")
    exact = np.stack(
        [np.mean([r for _, r in trials], axis=0) for trials in by_key.values()]
    )
    gain = Counter()
    loss = Counter()
    for trials in by_key.values():
        for source, r in trials:
            for method, delta in zip(METHODS, r[2:-1] - r[1], strict=True):
                if delta:
                    dest = gain if delta > 0 else loss
                    dest[method, source] += 1 / len(trials)
    return exact, gain, loss


def report_center(mat, keep):
    rows, gain, loss = alternatives(mat)
    print("center keep aspect", keep, rows.sum(axis=0))
    diff = rows[:, 2:-1] - rows[:, 1:2]
    print(
        "net gains/losses by alternative",
        diff.clip(min=0).sum(axis=0),
        (-diff).clip(min=0).sum(axis=0),
    )
    for name, totals in (("gained", gain), ("lost", loss)):
        print(name, "by method and source slot", dict(sorted(totals.items())))


def reading(scores, answers):
    real = np.array(sum(x.r.l.reference(), ()))
    totals = defaultdict(list)
    print("asked unaided", *METHODS, "correct length")
    for (sh, keep), s in scores.items():
        mat = np.column_stack([s, answers[sh]])
        totals["real"].append(t.decide(mat, real))
        for ctrl in x.c.controls(mat):
            totals["intact"].append(t.decide(ctrl, q.BASE))
            for dst, src in ((4, 13), (13, 4)):
                alt = ctrl.copy()
                alt[dst] = ctrl[src]
                key = q.BASE.copy()
                key[dst] = key[src]
                totals[f"{q.BASE[dst]}→{key[dst]}"].append(t.decide(alt, key))
        if sh == t.CENTER:
            report_center(mat, keep)
    for name, rows in totals.items():
        print(name, len(rows), np.sum(rows, axis=0))


def sensitivity(scores, answers):
    """Post hoc. Rerun all 100 changes across the existing shifts."""
    outcomes = []
    for shift in x.r.SHIFTS:
        pair = []
        for keep in (False, True):
            mat = np.column_stack([scores[shift, keep], answers[shift]])
            rows, _, _ = alternatives(mat)
            pair.append(rows.sum(axis=0))
        outcomes.append(pair)
    totals = np.asarray(outcomes)
    print("shift mean square and preserved", totals.mean(axis=0).round(3))
    wins = (totals[:, :, 2:-1] > totals[:, :, 1:2]).all(axis=1)
    print("improved on both", wins.sum(axis=0))
    nine = np.array([answers[sh][3, 2] for sh in x.r.SHIFTS])
    for d in (1, 2):
        print(
            "pooled wins, 9 called",
            d,
            int(wins[nine == d, 2].sum()),
            "of",
            int((nine == d).sum()),
        )


def run():
    data = f.inputs()
    old = [x.tight(data[0][35], b, t.CENTER) for b in x.r.boxes()[:9]]
    extra = folio_bank(data[1])
    rows = list(t.samples(data))
    scores, targets = scenes(data)
    masks = (
        extra
        + [a for _, _, _, a in rows]
        + [a for group in targets.values() for a in group]
    )
    feats = np.stack([t.count.describe(a) for a in masks])
    for seed in SEEDS:
        print("seed", seed)
        raw, answers = classify(old, extra, feats, seed)
        print("definition scores on folios 1–9", raw[:9, 0].round(4))
        start = 9 + len(rows) + 14 * list(targets).index(t.CENTER)
        print(
            "9, 10 and 11 at center by bank", raw[start + np.array([3, 4, 13])].round(4)
        )
        isolated(rows, answers[: len(rows)])
        blocks = answers[len(rows) :].reshape(-1, 14, len(METHODS))
        print(
            "calls of two by shift on 9, 10 and 11",
            (blocks[:, [3, 4, 13]] == 2).sum(axis=0),
        )
        by_shift = dict(zip(targets, blocks, strict=True))
        reading(scores, by_shift)
        sensitivity(scores, by_shift)


if __name__ == "__main__":
    run()
