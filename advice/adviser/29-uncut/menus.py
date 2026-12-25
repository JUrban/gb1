"""Ask for up to five extra spellings on a row. The ranker has no reference input."""

import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

KITS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KITS / "28-families"))
from families import edits, familiar, fit
from slots import adjusted, donor_prior


def rotate(addresses, counts):
    if len(addresses) < 2 or len(set(addresses)) != len(addresses):
        raise ValueError("need a set of different rows to rotate")
    order = sorted(range(len(addresses)), key=lambda i: (counts[i], addresses[i]))
    return dict(zip(order, order[1:] + order[:1], strict=True))


def groups(addresses, keys):
    index = defaultdict(list)
    for i, k in enumerate(keys):
        index[tuple(k[:2])].append(i)
    return [index[key] for key in addresses]


def row_scores(indices, features, bank):
    """Maximise the score of each type over the **entire row**."""
    ids = [i for group in indices for i in group]
    nq = len(bank["vocab"]) + len(bank["novel"])
    result = np.full((len(indices), nq), -np.inf, dtype=np.float32)
    if ids:
        q = features[ids]
        v = familiar(q, bank)
        n = adjusted(q, bank, donor_prior(bank), 0.5)
        offset = 0
        for i, group in enumerate(indices):
            end = offset + len(group)
            if group:
                result[i, : v.shape[1]] = v[offset:end].max(axis=0)
                result[i, v.shape[1] :] = n[offset:end].max(axis=0)
            offset = end
    return result


def support(pool):
    return Counter(dest for src in set(pool) for dest in edits(src))


def menus(pool, bank, images):
    """Familiar and new columns are each alphabetical. Sort any remaining ties globally."""
    all_words = bank["vocab"].tolist() + bank["novel"].tolist()
    split = len(bank["vocab"])
    letter = np.argsort(np.asarray(all_words), kind="stable")
    valid = letter[np.array([all_words[i] not in pool for i in letter])]
    votes = support(pool)
    counts = np.array([votes[all_words[j]] for j in valid])
    freq = np.array([len(bank["by"].get(all_words[j], ())) for j in valid])

    def top(cols, values):
        k = cols[np.argsort(-values, kind="stable")[:5]]
        return [all_words[j] for j in k]

    # At most len(training occurrences) votes for any spelling by frequency.
    yield "text", top(valid, counts * (len(bank["X"]) + 1) + freq)
    preferred = valid < split
    for name, scores in images.items():
        sel = scores[valid]
        if not np.isfinite(sel).any():
            for kind in ["known", "merged", "plus"]:
                yield name + "_" + kind, []
            continue
        if not np.isfinite(sel).all():
            raise ValueError("partial or corrupt row")
        yield name + "_known", top(valid[preferred], sel[preferred])
        yield name + "_merged", top(valid, sel)
        yield name + "_plus", top(valid, sel + 0.1 * (counts > 0))


def propose(fold, addresses, pools, bank_data, auto):
    k, w, x, g = bank_data
    for p, r in k[g != fold, :2]:
        if (p, r) in addresses:
            raise ValueError("query row in training gallery")
    b = fit(w[g != fold], x[g != fold])
    ga = groups(addresses, auto[0])
    gl = groups(addresses, k[g == fold])
    auto_scores = row_scores(ga, auto[1], b)
    labelled_scores = row_scores(gl, x[g == fold], b)
    other = rotate(addresses, list(map(len, ga)))
    records = []
    for i, key in enumerate(addresses):
        images = {
            "auto": auto_scores[i],
            "swap": auto_scores[other[i]],
            "labels": labelled_scores[i],
        }
        choices = dict(menus(pools[i], b, images))
        if any(
            len(m) > 5 or set(m) & pools[i] or len(m) != len(set(m))
            for m in choices.values()
        ):
            raise ValueError("invalid proposal")
        records.append(
            {
                "row": key,
                "fold": fold,
                "automatic": len(ga[i]),
                "labelled": len(gl[i]),
                "choices": choices,
            }
        )
    return records, set(b["by"]), set(b["donors"])
