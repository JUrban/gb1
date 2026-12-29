"""Perturb only target letter windows. Recompute the complete question policy."""

from collections import Counter, defaultdict
from dataclasses import replace
from random import Random
from statistics import mean

import numpy as np

from example139 import photographs, r
from score139 import evaluate, names


def shifts(keys, seed):
    rng = Random(seed)
    return {k: (rng.randint(-5, 5), rng.randint(-5, 5)) for k in sorted(keys)}


def windows(study, coords, images, offset):
    out = []
    for k in study.keys:
        p, x, y = coords[k]
        u, v = offset.get(k, (0, 0))
        for dx in (-43, 44) if study.ops[k] == ">" else (-27, 41):
            out.append(r.patch(images[p], x + u + dx, y + v))
    return np.array(out)


def displaced(study, crops, source, source_key):
    labels = np.array([c for k in sorted(source_key) for c in names(source_key[k])])
    if tuple(sorted(set(labels))) != study.alphabet:
        raise ValueError("wrong source")
    # All target similarities have the same left operand.
    all_sim = r.similarity(crops, np.concatenate([source, crops]))
    cross = all_sim[:, : len(source)]
    scores = np.column_stack([cross[:, labels == c].max(1) for c in study.alphabet])
    return replace(study, scores=scores, sims=all_sim[:, len(source) :])


def run():
    records = list(photographs())
    coords, _, _ = r.reader.logic132.read()
    images = r.reader.ink132.images(coords)
    keys = [k for _, study, _ in records for k in study.keys]
    for (photo, study, key), (_, other, source_key) in zip(
        records, reversed(records), strict=True
    ):
        source = windows(other, coords, images, {})
        baseline = []
        uniform = []
        trials = defaultdict(list)
        for seed in range(139000, 139100):
            target = windows(study, coords, images, shifts(keys, seed))
            moved = displaced(study, target, source, source_key)
            base = moved.initial()
            baseline.append(sum(s == base[k] for k, s in key.items()))
            all_answers = {
                k: evaluate(moved, key, base, k, names(key[k])) for k in moved.keys
            }
            uniform.append(mean(t.net for t in all_answers.values()))
            for policy in ("recurring", "unfamiliar", "outside"):
                ask = moved.rank(policy)[0][0]
                t = (
                    all_answers[ask]
                    if policy != "outside"
                    else evaluate(moved, key, base, ask, names(key[ask]), True)
                )
                trials[policy].append((ask, t))
            if "51.11b" in key:
                trials["fixed"].append(("51.11b", all_answers["51.11b"]))
        print(photo, "initial", mean(baseline), "uniform", mean(uniform))
        for policy, events in trials.items():
            asked = Counter(k for k, _ in events)
            print(policy, "requests", asked.most_common())
            print(
                "per 100 fixes",
                sum(len(t.fixes) for _, t in events),
                "harms",
                sum(len(t.harms) for _, t in events),
                "net counts",
                sorted(Counter(t.net for _, t in events).items()),
            )
            print(
                "net old letters",
                sum(t.old for _, t in events),
                "fixes by site",
                Counter(k for _, t in events for k in t.fixes).most_common(),
            )
        print(
            "recurring vs unfamiliar",
            Counter(
                int(a.net > b.net) - int(a.net < b.net)
                for (_, a), (_, b) in zip(
                    trials["recurring"], trials["unfamiliar"], strict=True
                )
            ),
        )


if __name__ == "__main__":
    run()
