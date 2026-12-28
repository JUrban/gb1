"""Offline comparison of largest, free and agreed component search."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

import collect96 as c


def load(folder):
    meta = json.loads((folder / "index.json").read_text())
    with np.load(folder / "tiles.npz", allow_pickle=False) as f:
        feat = {k: c.d.a.r.scoring.features(f[k])["whole"] for k in f.files}
    expected = {
        f"{k}-{i}" for k, row in meta.items() for i in range(len(row["components"]))
    }
    if expected != set(feat):
        raise ValueError("cache mismatch")
    return meta, feat


def training(meta):
    first = defaultdict(dict)
    for k, r in sorted(meta.items()):
        if (
            k in c.d.IST
            or r["word"] != r["written"]
            or r["logp"] < -1
            or len(r["components"]) != 1
        ):
            continue
        first[r["word"]].setdefault(r["photo"], k)
    return first


def bank(first, photo):
    pool = {}
    for word, items in sorted(first.items()):
        refs = [k for p, k in items.items() if p != photo]
        if len(refs) >= 4:
            pool[word] = refs[:4]
    return pool


def matrices(pool, features):
    exemplars = np.array([[features[k + "-0"] for k in keys] for keys in pool.values()])
    # Average dot products, without renormalizing the class mean.
    return [exemplars[:, i::2, :].mean(axis=1) for i in (0, 1)]


def best(m):
    return tuple(map(int, np.unravel_index(np.argmax(m), m.shape)))


def blind(x, y):
    a, b = x.round(12), y.round(12)
    both = ((x + y) / 2).round(12)
    large = best(both[:1])
    free = best(both)
    first, second = best(a), best(b)
    agreed = first if first == second and first[0] != 0 else large
    return dict(largest=large, free=free, agreed=agreed, a=first, b=second), both


def challenge(propose, judge, templates, truth, fixed=None):
    # Pick the foil entirely from the proposal gallery.
    similarity = (templates @ templates[truth]).round(12)
    similarity[truth] = -np.inf
    rival = int(similarity.argmax())
    p, j = propose.round(12), judge.round(12)
    out = {}
    for label, idea in [("true", truth), ("foil", rival)]:
        component = int(p[:, idea].argmax()) if fixed is None else fixed
        out[label] = dict(
            component=component,
            before=int(j[0].argmax()) == idea,
            after=int(j[component].argmax()) == idea,
        )
    return out


def trial(key, r, features, names, mat):
    query = np.array([features[f"{key}-{i}"] for i in range(len(r["components"]))])
    left, right = mat
    x, y = query @ left.T, query @ right.T
    picks, both = blind(x, y)
    truth = names.index(r["word"])
    return dict(
        key=key,
        page=int(key[:3]),
        word=r["word"],
        marked=r["word"] != r["written"],
        n=len(query),
        size=len(names),
        guesses={k: (i, names[j]) for k, (i, j) in picks.items()},
        ceiling=bool((both.argmax(axis=1) == truth).any()),
        top_tie=bool(np.count_nonzero(both == both.max()) > 1),
        ab=challenge(x, y, left, truth),
        ba=challenge(y, x, right, truth),
    )


def trials(meta, feat):
    first = training(meta)
    galleries = {}
    eligible = []
    demo = []
    omitted = Counter()
    for k, r in sorted(meta.items()):
        demonstration = k in c.d.IST
        n = len(r["components"])
        if not demonstration and n < 2:
            omitted["one" if n else "empty"] += 1
            continue
        photo = r["photo"]
        if photo not in galleries:
            pool = bank(first, photo)
            galleries[photo] = (list(pool), matrices(pool, feat))
        names, mat = galleries[photo]
        if r["word"] not in names:
            if demonstration:
                raise ValueError("demo missing from vocabulary")
            omitted["out_of_vocabulary"] += 1
            continue
        result = trial(k, r, feat, names, mat)
        (demo if demonstration else eligible).append(result)
    return eligible, demo, omitted


def change(rows, before, after, moved):
    wins, losses, neutral = [], [], []
    net = Counter()
    for r in rows:
        net[r["page"]] += 0
        a, b = before(r), after(r)
        delta = int(b) - int(a)
        net[r["page"]] += delta
        if delta != 0:
            (wins if delta > 0 else losses).append(r["key"])
        elif moved(r):
            neutral.append(r["key"])
    return dict(
        before=sum(int(before(r)) for r in rows),
        after=sum(int(after(r)) for r in rows),
        gained=wins,
        lost=losses,
        moved_neutral=len(neutral),
        moved=sum(int(moved(r)) for r in rows),
        pages_up=sum(x > 0 for x in net.values()),
        pages_down=sum(x < 0 for x in net.values()),
    )


def blind_change(rows, mode):
    return change(
        rows,
        lambda r: r["guesses"]["largest"][1] == r["word"],
        lambda r: r["guesses"][mode][1] == r["word"],
        lambda r: r["guesses"][mode][0] != 0,
    )


def prompted_change(rows, split, idea):
    return change(
        rows,
        lambda r: r[split][idea]["before"],
        lambda r: r[split][idea]["after"],
        lambda r: r[split][idea]["component"] != 0,
    )


def summary(rows):
    return dict(
        n=len(rows),
        words=len({r["word"] for r in rows}),
        pages=len({r["page"] for r in rows}),
        ceiling=sum(r["ceiling"] for r in rows),
        top_ties=sum(r["top_tie"] for r in rows),
        free=blind_change(rows, "free"),
        agreed=blind_change(rows, "agreed"),
        prompted={
            s: {idea: prompted_change(rows, s, idea) for idea in ["true", "foil"]}
            for s in ["ab", "ba"]
        },
    )


def analyze(folder):
    rows, demo, omitted = trials(*load(folder))
    return dict(
        all=summary(rows),
        marked=summary([r for r in rows if r["marked"]]),
        bare=summary([r for r in rows if not r["marked"]]),
        vocabulary_range=[min(r["size"] for r in rows), max(r["size"] for r in rows)],
        excluded=omitted,
        demo=demo,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    print(json.dumps(analyze(ap.parse_args().folder), sort_keys=True, indent=2))
