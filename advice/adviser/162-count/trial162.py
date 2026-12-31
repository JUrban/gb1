"""Apply isolated count decisions to the registered 161 reading task."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

import count162 as count

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "161-folios"))
import question161 as q

f, x = q.f, q.x
CENTER = (0, 0)
METHODS = ("width", "nine", "modern", "ocr")


def records(path):
    return [tuple(map(int, line.split())) for line in path.read_text().splitlines()]


def samples(data):
    images, photos, _ = data
    masks = dict(images)
    for rec in json.loads((x.f.ROOT / "annotations/pages_manifest.json").read_text()):
        p = rec["page"]
        if p in (83, 86, 93):
            if photos[p] != rec["photo"]:
                raise ValueError("check development photos")
            masks[p] = x.ink.ink_mask(x.ink.darkness(x.ink.from_original(rec)))

    def item(group, p, d, b):
        return group, p, 1 + int(d >= 10), x.tight(masks[p], b, CENTER)

    for p, _, d, *b in records(HERE / "matrix.tsv"):
        yield item("matrix", p, d, b)
    for d, b in zip(sum(x.r.l.reference(), ()), x.r.boxes()[11:], strict=True):
        yield item("lists", 35, d, b)
    for p, row, d, *b in x.marks():
        if p == 35 and row in (17, 23):
            yield item("lists", p, d, b)
        elif d < 10:
            yield item("singles", p, d, b)
    for _, d, *b in records(HERE.parent / "158-index" / "preceding.tsv"):
        if d != 1:
            yield item("singles", 39, d, b)
    for i, (_, *b) in enumerate(records(HERE.parent / "157-fractions" / "digits.tsv")):
        if i in x.r.digits.t.AGREED:
            yield item("fractions", 40, x.r.digits.t.AGREED[i], b)
    for p, (im, b) in f.folios(images, photos, False).items():
        if p < 100:
            yield "folios", p, 2, x.tight(im, b, CENTER)


def isolated(data, models):
    rows = list(samples(data))
    obs = count.predict([r[3] for r in rows], models, q.threshold(data[0][35], CENTER))
    print("group, length, n, correct/pass for", *METHODS)
    for group, d in sorted({(g, y) for g, _, y, _ in rows}):
        use = [i for i, (g, p, y, a) in enumerate(rows) if g == group and y == d]
        print(
            group,
            d,
            len(use),
            *[
                (int((v[use] == d).sum()), int((v[use] == 0).sum()))
                for v in obs.values()
            ],
        )
    print(
        "predictions for the new 10 and 11",
        {k: list(map(int, v[-16:-14])) for k, v in obs.items()},
    )
    return rows, obs


def decide(mat, key):
    """Read without help, then ask at the first length conflict at most once."""
    scores = mat[:, :11][np.arange(14), q.PAGES - 1].sum(axis=1)

    def best(allowed):
        keep = np.where(allowed, scores, -np.inf)
        if (keep >= keep.max() - 1e-10).sum() != 1:
            raise ValueError("tie")
        return q.PAGES[keep.argmax()]

    raw = best(True)
    ask = np.flatnonzero((raw >= 10) != q.DOUBLE)
    initial = int(np.array_equal(raw, key))
    # Columns: question, exact unaided, exact per counter, exact with true length.
    if not len(ask):
        return np.array([0] + [initial] * (len(METHODS) + 2))
    j = ask[0]
    exact = {0: initial}
    for size in (1, 2):
        page = best((q.PAGES[:, j] >= 10) == (size == 2))
        exact[size] = int(np.array_equal(page, key))
    answers = [exact[d] for d in mat[j, 11:]]
    return np.array([1, initial, *answers, exact[1 + int(key[j] >= 10)]])


def exhaustive(mat):
    by_case = defaultdict(list)
    loss_by_label = defaultdict(Counter)
    for ctrl in x.c.controls(mat):
        for i, xs, changed in x.c.changed(ctrl):
            key = q.BASE.copy()
            key[x.r.SLICES[i]] = xs
            outcome = decide(changed, key)
            by_case[tuple(key)].append(outcome)
            # For a lost correct reading we know the unaided winner was
            # the key. Locate the first count disagreement on that page.
            if outcome[0] and outcome[1]:
                j = np.flatnonzero((key >= 10) != q.DOUBLE)[0]
                for name, success in zip(METHODS, outcome[2:-1], strict=True):
                    if not success:
                        loss_by_label[name][tuple(key), int(key[j])] += 1
    if len(by_case) != 100:
        raise ValueError("incomplete donor set")
    for changed in False, True:
        cases = np.stack(
            [
                np.mean(v, axis=0)
                for k, v in by_case.items()
                if np.any((np.asarray(k) >= 10) != q.DOUBLE) == changed
            ]
        )
        print("digit count changes", changed, len(cases), cases.sum(axis=0))
    out = np.stack([np.mean(v, axis=0) for v in by_case.values()])
    print("all", out.sum(axis=0))
    delta = out[:, 2:-1] - out[:, 1:2]
    print(
        "gains",
        delta.clip(min=0).sum(axis=0),
        "losses",
        (-delta).clip(min=0).sum(axis=0),
    )
    for name, loss in loss_by_label.items():
        weighted = Counter()
        for (key, d), n in loss.items():
            weighted[d] += n / len(by_case[key])
        print("lost correct readings by number", name, dict(weighted))
    return out


def study(data, models):
    book = f.folios(data[0], data[1], False)
    counters = {}
    for shift in x.r.SHIFTS:
        targets = [x.tight(data[0][35], b, shift) for b in x.r.boxes()[11:]]
        for i, p in ((4, 10), (13, 11)):
            targets[i] = x.tight(*book[p], shift)
        counters[shift] = count.predict(
            targets, models, q.threshold(data[0][35], shift)
        )
    for j in (4, 13):
        print(
            "decisions by shift",
            j,
            [dict(Counter(int(v[k][j]) for v in counters.values())) for k in METHODS],
        )

    key = np.array(sum(x.r.l.reference(), ()))
    print("asked unaided", *METHODS, "correct length")
    for keep in (False, True):
        print("keep aspect", keep)
        cases = defaultdict(list)
        for sh, cn in counters.items():
            _, scores, _ = f.trial(*data, book, sh, False, keep)
            mat = np.column_stack([scores["loop"]] + [cn[k] for k in METHODS])
            cases["real"].append(decide(mat, key))
            for ctrl in x.c.controls(mat):
                cases["intact"].append(decide(ctrl, q.BASE))
                for dst, src in ((4, 13), (13, 4)):
                    t = ctrl.copy()
                    t[dst] = ctrl[src]
                    y = q.BASE.copy()
                    y[dst] = q.BASE[src]
                    cases[f"{q.BASE[dst]}→{y[dst]}"].append(decide(t, y))
            if sh == CENTER:
                exhaustive(mat)
        for k, v in cases.items():
            print(k, len(v), np.sum(v, axis=0))


def training(im):
    singles = [x.tight(im, b, CENTER) for b in x.r.boxes()[:9]]
    return count.models(singles)


if __name__ == "__main__":
    data = f.inputs()
    models = training(data[0][35])
    isolated(data, models)
    study(data, models)
