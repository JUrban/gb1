"""Apply the four count policies to both sources for 10 and 11."""

from collections import defaultdict

import numpy as np

import counts164 as a

t, x, q = a.t, a.x, a.s.q
REAL = np.array(sum(x.r.l.reference(), ()))


def source_ids(rows, folios):
    ids = [i for i, r in enumerate(rows) if r.group == "lists"][:14]
    if [rows[i].box for i in ids] != list(x.r.boxes()[11:]):
        raise ValueError("wrong trial order")
    if folios:
        for j, p in [(4, 10), (13, 11)]:
            (ids[j],) = [
                i for i, r in enumerate(rows) if r.group == "folios" and r.page == p
            ]
    return ids


def scores(rows, images, ids, shift, keep):
    """160's loop order on 14 isolated targets, with 161's optional replacements."""
    labels = [a.Mark("train", 35, 1, b) for b in x.r.boxes()[:11]]
    targets = [a.crop(images, rows[i], shift) for i in ids]
    ref = np.stack([x.feature(a.crop(images, r, shift), keep) for r in labels])
    raw = np.stack([x.feature(m, keep) for m in targets]) @ ref.T
    return x.order(raw, [x.loop(m) for m in targets])


def trials():
    by_key = defaultdict(list)
    for ctrl in x.c.controls(np.arange(14)):
        for i, xs, ids in x.c.changed(ctrl):
            key = q.BASE.copy()
            key[x.r.SLICES[i]] = xs
            by_key[tuple(key)].append(ids)
    if len(by_key) != 100:
        raise ValueError("expected 100 distinct changed pages")
    for key, variants in by_key.items():
        for ids in variants:
            yield ids, np.asarray(key), 1 / len(variants)


def controls(mat):
    yield "actual", t.decide(mat, REAL)
    for ctrl in x.c.controls(mat):
        yield "intact", t.decide(ctrl, q.BASE)
        for dst, src in ((4, 13), (13, 4)):
            alt = ctrl.copy()
            alt[dst] = ctrl[src]
            key = q.BASE.copy()
            key[dst] = key[src]
            yield f"{q.BASE[dst]}→{key[dst]}", t.decide(alt, key)


def effects(s, cases):
    """Get credit for each possible answer once. The policies only select answers."""
    hits = np.zeros((14, 3))
    losses = np.zeros_like(hits)
    asks = np.zeros(14)
    baseline = ideal = 0.0
    for ids, key, w in cases:
        page = s[ids]
        (winner,) = x.r.winners(page, "set")
        raw = np.array(sum(winner, ()))
        conflict = np.flatnonzero((raw >= 10) != q.DOUBLE)
        correct = int(np.array_equal(raw, key))
        baseline += w * correct
        if not len(conflict):
            ideal += w * correct
            continue
        source = ids[conflict[0]]
        asks[source] += w
        # For this ranking a pass, a one and a two are the only actions.
        answers = t.decide(np.column_stack([page, np.tile([0, 1, 2, 0], (14, 1))]), key)
        if not answers[0] or answers[1] != correct:
            raise ValueError("ranking disagreement")
        delta = answers[2:5] - correct
        hits[source] += w * delta.clip(min=0)
        losses[source] += w * (-delta).clip(min=0)
        ideal += w * answers[-1]
    return baseline, ideal, asks, hits, losses


def apply(effect, choices):
    base, ideal, asks, hits, losses = effect
    idx = (np.arange(14)[:, None], choices)
    gain = hits[idx]
    loss = losses[idx]
    passed = asks @ (choices == 0)
    exact = base + (gain - loss).sum(axis=0)
    return np.r_[base, exact, ideal], gain, loss, passed


def scenes(rows, images, ids):
    cases = list(trials())
    for shift in a.SHIFTS:
        for keep in (False, True):
            mat = scores(rows, images, ids, shift, keep)
            yield shift, keep, mat, effects(mat, cases)


def report(scenes, ids, grid):
    checks = defaultdict(list)
    tables = defaultdict(list)
    for sh, keep, mat, effect in scenes:
        answers = a.decisions(grid, sh)[ids]
        full = np.column_stack([mat, answers])
        result = apply(effect, answers)
        tables[keep].append(result)
        if sh == t.CENTER:
            print("center", keep, result[0])
        for k, r in controls(full):
            checks[k].append(r)
    totals = []
    for keep, entries in tables.items():
        exact, gain, loss, passed = [np.stack(seq) for seq in zip(*entries)]
        totals.append(exact)
        print("aspect", keep, "mean", exact.mean(axis=0).round(3))
        print(
            "questions",
            round(
                float(np.mean([e[2].sum() for _, k, _, e in scenes if k == keep])), 3
            ),
        )
        print(
            "gain",
            gain.sum(axis=1).mean(axis=0),
            "loss",
            loss.sum(axis=1).mean(axis=0),
            "pass",
            passed.mean(axis=0),
        )
        for label, v in (("two stable gains", gain), ("two stable losses", loss)):
            print(
                label,
                {
                    i: round(float(c), 4)
                    for i, c in enumerate(v[:, :, -1].mean(axis=0))
                    if c
                },
            )
    results = np.stack(totals)
    wins = (results[:, :, 1:-1] > results[:, :, :1] + 1e-9).all(axis=0)
    print("wins on both", wins.sum(axis=0))
    for name, v in checks.items():
        changes = np.array(v)[:, 2:-1] - np.array(v)[:, 1:2]
        print(
            name,
            len(v),
            np.sum(v, axis=0),
            "losses",
            (-changes).clip(min=0).sum(axis=0),
        )


def run():
    rows, images, bank = a.inputs()
    feats = a.features(rows, images)
    predicted = {}
    for seed in a.s.SEEDS:
        print("isolated seed", seed)
        predicted[seed] = a.predict(bank, feats, seed)
        a.isolated(rows, predicted[seed])
    a.diagnose(rows, images, feats, predicted[162])
    print(
        "columns for exact: unaided",
        *a.POLICIES,
        "true count. Controls start with #asked.",
    )
    for folios in (True, False):
        ids = source_ids(rows, folios)
        ready = list(scenes(rows, images, ids))
        for seed, grid in predicted.items():
            print("folios", folios, "seed", seed)
            report(ready, ids, grid)


if __name__ == "__main__":
    run()
